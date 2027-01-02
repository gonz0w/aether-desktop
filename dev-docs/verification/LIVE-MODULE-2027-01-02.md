# Persistent module host session · January 2, 2027

Desktop #52 and Aether #411. The [development builder](../../tools/maintenance/AETHER-PACKAGING.md#build-the-persistent-module-pair)
used Aether #703 and Go 1.27.2. The [receipt](LIVE-MODULE-2027-01-02.json)
records source, tool and target identities and loader output.

Two host Go processes used the public Rust socket implementation.
A simulated FVWM peer checked the inherited pipe references, selectors
and command bytes. It sent a 256-word configuration packet, two
end markers, two status messages and an unrelated message. The panel
finished startup once after the first exchange. Both the ordinary and
short-transfer runs completed three exchanges on one connection
(168 panel bytes including acknowledgements, 267 worker bytes).
The short run limited pipe payloads to three bytes and socket payloads
to five. Both processes exited successfully after manager EOF.

Separate controls rejected invalid flags, lengths, a nonempty end marker,
partial header and body, early EOF and wrong or incomplete requests.
The worker kept reading through 4,100 idle replies and rejected EOF
before service. An initial link required a heap allocation for a pipe
frame. One fixed frame now belongs to the single outstanding operation.
Both target images passed closure, stack, trap and loader checks.
The original socket builder reproduced both #779 executables byte for
byte.

The panel drains configuration without applying settings. The status
reply still reports unavailable data. Idle retries yield and consume
supervisor work. Long-lived scheduling, real FVWM startup, X drawing,
interactive input and a new installed boot remain unverified. No guest
or media was used.
