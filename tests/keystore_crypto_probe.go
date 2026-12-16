// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2 of the License, or
// (at your option) any later version.
package main

import (
	"bytes"
	"crypto/cipher"
	"fmt"
	"os"

	"golang.org/x/crypto/argon2"
	"golang.org/x/crypto/chacha20poly1305"
)

// Public fixed fixture only. Deterministic inputs must never protect real data.
// This checks interoperability and API refusal, without qualifying protected
// input, memory protection, wiping, key custody or managed copies.
func run() error {
	password := []byte("FVWM-X public keystore probe only")
	ad := []byte("KEYSTORE-01|v=1|consumer=clipboard|store=7|purpose=passphrase|" +
		"argon2id=19,t=2,m=65536,p=1")
	recoveryAD := []byte("KEYSTORE-01|v=1|consumer=clipboard|store=7|purpose=recovery")
	salt := make([]byte, 16)
	nonce := make([]byte, 24)
	recoveryNonce := make([]byte, 24)
	data := make([]byte, 32)
	recoveryKey := make([]byte, 32)
	for i := range salt {
		salt[i] = byte(i)
	}
	for i := range nonce {
		nonce[i] = byte(16 + i)
		recoveryNonce[i] = byte(48 + i)
	}
	for i := range data {
		data[i] = byte(64 + i)
		recoveryKey[i] = byte(128 + i)
	}
	key := argon2.IDKey(password, salt, 2, 64*1024, 1, 32)
	aead, err := chacha20poly1305.NewX(key)
	if err != nil {
		return fmt.Errorf("initialize")
	}
	wrapped := aead.Seal(nil, nonce, data, ad)
	plain, err := aead.Open(nil, nonce, wrapped, ad)
	if err != nil || !bytes.Equal(plain, data) || len(wrapped) != 48 {
		return fmt.Errorf("roundtrip")
	}
	wrongKey := bytes.Clone(key)
	wrongKey[0] ^= 1
	wrongAEAD, err := chacha20poly1305.NewX(wrongKey)
	if err != nil || !rejects(wrongAEAD, nonce, wrapped, ad) {
		return fmt.Errorf("wrong-key")
	}
	wrongAD := bytes.Clone(ad)
	wrongAD[0] ^= 1
	if !rejects(aead, nonce, wrapped, wrongAD) {
		return fmt.Errorf("wrong-ad")
	}
	changed := bytes.Clone(wrapped)
	changed[len(changed)-1] ^= 1
	if !rejects(aead, nonce, changed, ad) {
		return fmt.Errorf("tag")
	}
	if !rejects(aead, nonce, wrapped[:len(wrapped)-1], ad) ||
		!rejects(aead, nonce, wrapped[:15], ad) {
		return fmt.Errorf("truncation")
	}
	recoveryAEAD, err := chacha20poly1305.NewX(recoveryKey)
	if err != nil {
		return fmt.Errorf("recovery-initialize")
	}
	recovered := recoveryAEAD.Seal(nil, recoveryNonce, data, recoveryAD)
	plain, err = recoveryAEAD.Open(nil, recoveryNonce, recovered, recoveryAD)
	if err != nil || !bytes.Equal(plain, data) || len(recovered) != 48 ||
		!rejects(recoveryAEAD, recoveryNonce, recovered, ad) {
		return fmt.Errorf("recovery")
	}
	_, err = fmt.Printf("wrapped=%x controls=roundtrip,wrong-key,wrong-ad,"+
		"tag,truncation,recovery\n", wrapped)
	return err
}

func rejects(aead cipher.AEAD, nonce, wrapped, ad []byte) bool {
	_, err := aead.Open(nil, nonce, wrapped, ad)
	return err != nil
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintf(os.Stderr, "FAIL %s\n", err)
		os.Exit(1)
	}
}
