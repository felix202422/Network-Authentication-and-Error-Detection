# 11. CRC32 error detection

A **checksum** is a small value computed from a message, used to detect changes to that message.
This project uses **CRC32** (a cyclic redundancy check producing a 32-bit result) from Python's
`zlib` module.

## How the checksum is computed

Both applications use the same function. It takes the payload and:

1. serialises it to JSON with keys sorted and no extra whitespace — a **canonical** form, so the
   two sides cannot disagree merely because their JSON formatting differs;
2. encodes that text as UTF-8;
3. computes `zlib.crc32` over the bytes, masks it to 32 bits, and formats it as **eight lowercase
   hexadecimal characters**.

In Python:

```python
raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
crc32 = f"{zlib.crc32(raw) & 0xffffffff:08x}"
```

For example, a payload like this:

```json
{"sequence":1,"sender_timestamp":"2026-11-30T14:05:25.074+00:00","message":"Hello from the lab client"}
```

becomes the canonical string (keys in alphabetical order, no spaces):

```text
{"message":"Hello from the lab client","sender_timestamp":"2026-11-30T14:05:25.074+00:00","sequence":1}
```

and the sender transmits both the payload and its CRC32 as one frame:

```json
{"type":"message","payload":{"sequence":1,"sender_timestamp":"2026-11-30T14:05:25.074+00:00","message":"Hello from the lab client"},"crc32":"e6fc1f78"}
```

## Verification on the server

1. The server takes the received `payload` and recomputes the CRC32 with exactly the same function.
2. It compares the received and calculated values with `hmac.compare_digest`.
3. It logs both values plus `CRC verification: PASS` or `FAIL`, and returns the result in the
   acknowledgement (`crc_valid: true` or `false`).

## Message frames and the CRC value

The frame carries the checksum **outside** the payload. This matters for the corruption demo: the
client computes the CRC from the original payload, then changes the transmitted text, so the
server's recomputation disagrees with the value in the frame.

## Deliberate corruption (the teaching demo)

1. Tick **Simulate transmission corruption (testing only)** in the client GUI.
2. Type a message and click **Send Message**.
3. The client appends `[CORRUPTED]` to the transmitted message *after* computing the checksum, then
   logs `Message sent: <text> [CORRUPTED]`.
4. The server logs different `Received CRC32` and `Calculated CRC32` values and reports
   `CRC verification: FAIL`. The client sees `CRC verification: FAIL` in the acknowledgement.

Real values observed during a verification run with the message `tampered payload`:

```text
Server: Message received: tampered payload [CORRUPTED]
Server: Received CRC32:   185c3732
Server: Calculated CRC32: f17b958c
Server: CRC verification: FAIL
```

That is the **expected** outcome — it proves the check works.

## What CRC32 does and does not do

| Question | Answer |
|---|---|
| Does it detect accidental changes? | Yes, in most cases: damaged bits almost always change the checksum. |
| Does it guarantee detection of every change? | No. Some rare changes leave the CRC unchanged. |
| Does it stop malicious tampering? | **No.** An attacker can edit the message and recompute the CRC. It is not a cryptographic MAC. |
| Is it encryption? | No. The message remains readable on the wire. |

For security-sensitive integrity, use a keyed HMAC or authenticated encryption, and protect the
transport with TLS. This project uses CRC32 strictly as a *learning tool* for error detection.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| CRC FAIL with the corruption box unticked | The payload changed between checksum and receipt, or the two sides use different serialisation | Check both `calculate_crc` functions are unchanged and both run Python 3 |
| CRC PASS with the box ticked | Unexpected — not observed in testing | Check that the checkbox is ticked *before* clicking Send, and inspect the transmitted text in the client log |
| Received/calculated values are identical but the client shows FAIL | This cannot happen in the current code — both logs use the same comparison | Record the exact logs and report an issue |

Next: [12 — Timestamps and acknowledgements](12-timestamps-and-acknowledgements.md).
