# 10. Sequence numbers

Every application message carries an explicit **sequence number**: a counter that tells the
receiver which message this is supposed to be.

## How the counter behaves

- The client starts at **1** and increments by one for every message it sends.
- The server starts by expecting **1**. For each message it compares the received number with the
  one it expects, records whether they match (`sequence_valid`), then advances its expectation by
  one — whether or not the check passed.
- The current expectation lives in memory, so restarting the server resets it to 1.

## Expected normal session

| Message | Client sends | Server expects | Result |
|---|---:|---:|---|
| First | 1 | 1 | PASS |
| Second | 2 | 2 | PASS |
| Third | 3 | 3 | PASS |

## What you see in the logs

Client:

```text
[<timestamp>] Sequence number: 1
[<timestamp>] Server acknowledgement for sequence 1
[<timestamp>] Sequence verification: PASS
```

Server:

```text
[<timestamp>] Sequence number: 1
[<timestamp>] Sequence valid: True
```

If the numbers disagree — for example because a message was injected or the session state
desynchronised — the server logs `Sequence valid: False` while still processing the message and
acknowledging it with `sequence_valid: false`, so the client displays `Sequence verification: FAIL`.

## Why bother, given that TCP is ordered?

TCP already delivers bytes in order within one connection, so at first sight the field seems
redundant. It is here for two teaching reasons:

1. It demonstrates **application-level tracking**: protocols often add their own ordering on top of
   the transport, because transport guarantees hold only inside a single connection and only for
   bytes that actually arrive.
2. It makes **state visible**: the logs show both sides agreeing (or disagreeing) about where they
   are in the conversation, which is exactly the debugging tool you want when a protocol breaks.

## Experiment

1. Send three messages without touching anything — expect PASS, PASS, PASS.
2. To see a **failing** sequence check, use the automated test, which deliberately sends an
   unexpected number (the GUI itself always sends the correct one):

   ```bash
   # on Ubuntu, with the server running
   python3 tests/protocol_test.py
   ```

   One of its checks sends sequence `99` where the server expects `4`, and the server answers with
   `sequence_valid: false` — the test reports `[PASS] sequence FAIL on unexpected number`.

If the two sides ever become desynchronised in a real session, restart **both** applications: the
expectation lives in memory and starts again at 1.

Next: [11 — CRC32 error detection](11-crc32-error-detection.md).
