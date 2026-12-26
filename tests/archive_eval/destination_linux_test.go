// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package archiveeval

import (
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"strings"
	"syscall"
	"testing"
)

const destination = "result"

var errDigest = errors.New("member digest")

// Fixture only. A single writer owns this fresh private parent throughout.
// Never merge into an existing tree. Roll back only successful creations,
// in reverse order, without recursive removal of unknown contents.
func privateCopy(ctx context.Context, root *os.Root, entries []Entry, want []Record) (err error) {
	if err = admit(ctx, entries); err != nil {
		return err
	}
	if len(entries) != len(want) {
		return errors.New("member count")
	}
	for i, e := range entries {
		if e.Name != want[i].Name || e.Size != want[i].Size {
			return errors.New("member metadata")
		}
	}
	if err = root.Mkdir(destination, 0700); err != nil {
		return err
	}
	owned := []string{destination}
	defer func() {
		if err != nil {
			for i := len(owned) - 1; i >= 0; i-- {
				if cleanup := root.Remove(owned[i]); cleanup != nil {
					err = errors.Join(err, cleanup)
				}
			}
		}
	}()
	dirs := make(map[string]bool)
	var buf [32768]byte
	for i, e := range entries {
		if err = ctx.Err(); err != nil {
			return err
		}
		for j := 0; j < len(e.Name); j++ {
			if e.Name[j] != '/' {
				continue
			}
			parent := destination + "/" + e.Name[:j]
			if !dirs[parent] {
				if err = root.Mkdir(parent, 0700); err != nil {
					return err
				}
				owned = append(owned, parent)
				dirs[parent] = true
			}
		}
		name := destination + "/" + e.Name
		f, openErr := root.OpenFile(name, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if openErr != nil {
			return openErr
		}
		owned = append(owned, name)
		sum := sha256.New()
		copyErr := copyEntry(ctx, io.MultiWriter(f, sum), e, buf[:])
		if err = errors.Join(copyErr, f.Close()); err != nil {
			return err
		}
		if fmt.Sprintf("%x", sum.Sum(nil)) != want[i].SHA256 {
			return errDigest
		}
	}
	return ctx.Err()
}

func privateRoot(t *testing.T) *os.Root {
	t.Helper()
	dir := t.TempDir()
	if err := os.Chmod(dir, 0700); err != nil {
		t.Fatal(err)
	}
	r, err := os.OpenRoot(dir)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		if err := r.Close(); err != nil {
			t.Error(err)
		}
	})
	if err := r.WriteFile("keep", []byte("original"), 0600); err != nil {
		t.Fatal(err)
	}
	return r
}

func checkKeep(t *testing.T, r *os.Root) {
	t.Helper()
	if b, err := r.ReadFile("keep"); err != nil || string(b) != "original" {
		t.Fatal("unrelated file changed", err)
	}
}

func TestDestinationReadback(t *testing.T) {
	ctx := context.Background()
	for _, a := range adapters {
		for _, set := range sets {
			t.Run(a.name+"/"+set, func(t *testing.T) {
				root := privateRoot(t)
				data, err := a.create(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				want, err := BuildManifest(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				entries, err := a.open(ctx, data)
				if err != nil {
					t.Fatal(err)
				}
				if err = privateCopy(ctx, root, entries, want); err != nil {
					t.Fatal(err)
				}
				checkKeep(t, root)
				expected := map[string]fs.FileMode{destination: 0700}
				for _, item := range want {
					name := destination + "/" + item.Name
					for i := range name {
						if name[i] == '/' {
							expected[name[:i]] = 0700
						}
					}
					expected[name] = 0600
					b, err := root.ReadFile(name)
					if err != nil || int64(len(b)) != item.Size || fmt.Sprintf("%x", sha256.Sum256(b)) != item.SHA256 {
						t.Fatal("disk content", name, err)
					}
				}
				err = fs.WalkDir(root.FS(), destination, func(name string, d fs.DirEntry, err error) error {
					if err != nil {
						return err
					}
					info, err := d.Info()
					if err != nil {
						return err
					}
					mode, ok := expected[name]
					if !ok || info.Mode().Perm() != mode || (mode == 0700 && !info.IsDir()) || (mode == 0600 && !info.Mode().IsRegular()) {
						return fmt.Errorf("unexpected path or mode %s", name)
					}
					delete(expected, name)
					return nil
				})
				if err != nil || len(expected) != 0 {
					t.Fatal(err, expected)
				}
			})
		}
	}
}

func TestDestinationConflicts(t *testing.T) {
	ctx := context.Background()
	for _, kind := range []string{"file", "directory", "link"} {
		t.Run(kind, func(t *testing.T) {
			r := privateRoot(t)
			var err error
			switch kind {
			case "file":
				err = r.WriteFile(destination, []byte("old"), 0600)
			case "directory":
				err = r.Mkdir(destination, 0700)
			case "link":
				err = r.Symlink("keep", destination)
			}
			if err != nil {
				t.Fatal(err)
			}
			before, err := r.Lstat(destination)
			if err != nil {
				t.Fatal(err)
			}
			want, err := BuildManifest(ctx, workload("mixed"))
			if err != nil {
				t.Fatal(err)
			}
			if err = privateCopy(ctx, r, workload("mixed"), want); !errors.Is(err, fs.ErrExist) {
				t.Fatal("conflict", err)
			}
			after, err := r.Lstat(destination)
			if err != nil || !os.SameFile(before, after) {
				t.Fatal("replaced conflict", err)
			}
			switch kind {
			case "directory":
				if files, err := fs.ReadDir(r.FS(), destination); err != nil || len(files) != 0 {
					t.Fatal("merged", err)
				}
			case "file":
				if b, err := r.ReadFile(destination); err != nil || string(b) != "old" {
					t.Fatal("overwrote file", err)
				}
			}
			checkKeep(t, r)
		})
	}
}

func TestDestinationRollback(t *testing.T) {
	for _, a := range adapters {
		for _, failure := range []string{"cancel", "read", "digest", "foreign"} {
			t.Run(a.name+"/"+failure, func(t *testing.T) {
				ctx, stop := context.WithCancel(context.Background())
				defer stop()
				r := privateRoot(t)
				data, err := a.create(ctx, workload("bytes"))
				if err != nil {
					t.Fatal(err)
				}
				entries, err := a.open(ctx, data)
				if err != nil {
					t.Fatal(err)
				}
				want, err := BuildManifest(ctx, workload("bytes"))
				if err != nil {
					t.Fatal(err)
				}
				reader := entries[1].Reader
				injected := false
				entries[1].Reader = manifestReader(func(p []byte) (int, error) {
					if !injected {
						injected = true
						return reader.Read(p)
					}
					// Confirm a complete file and a partial next file before interruption.
					for i, size := range []int64{MaxFileBytes, 32768} {
						st, err := r.Lstat(destination + "/" + entries[i].Name)
						if err != nil || st.Size() != size {
							return 0, errors.New("missing partial state")
						}
					}
					switch failure {
					case "cancel":
						stop()
					case "foreign":
						if err := r.WriteFile(destination+"/other", []byte("new"), 0600); err != nil {
							return 0, err
						}
					}
					return 0, io.ErrClosedPipe
				})
				if failure == "digest" {
					entries[1].Reader = reader
					want[1].SHA256 = strings.Repeat("0", 64)
				}
				err = privateCopy(ctx, r, entries, want)
				if err == nil {
					t.Fatal("partial success")
				}
				if failure == "cancel" && !errors.Is(err, context.Canceled) {
					t.Fatal(err)
				}
				if (failure == "read" || failure == "foreign") && !errors.Is(err, io.ErrClosedPipe) {
					t.Fatal(err)
				}
				if failure == "digest" && !errors.Is(err, errDigest) {
					t.Fatal(err)
				}
				if failure == "foreign" {
					if !errors.Is(err, syscall.ENOTEMPTY) {
						t.Fatal("lost cleanup error", err)
					}
					if b, e := r.ReadFile(destination + "/other"); e != nil || string(b) != "new" {
						t.Fatal("foreign file removed", e)
					}
					if _, e := r.Lstat(destination + "/large"); !errors.Is(e, fs.ErrNotExist) {
						t.Fatal("owned contents left", e)
					}
				} else if _, e := r.Lstat(destination); !errors.Is(e, fs.ErrNotExist) {
					t.Fatal("rollback failed", e)
				}
				checkKeep(t, r)
			})
		}
	}
}
