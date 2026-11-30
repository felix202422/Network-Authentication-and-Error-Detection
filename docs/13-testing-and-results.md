# 13. Testing and results

This document separates **tests you can reproduce**, **results already observed**, and **work still
pending**. Only mark a test as passed when you have seen it yourself.

## Test checklist

Run the server on Ubuntu first (see [08 — Application setup and run](08-application-setup-and-run.md)),
then the client on Kali.

| # | Test | Action | Expected result |
|---:|---|---|---|
| 1 | Network | From `clientA`, ping `192.168.56.254` and `192.168.57.10` | Replies, `0% packet loss` |
| 2 | Server startup | Start `server.py` with `APP_USERNAME` / `APP_PASSWORD` | Status green, listening on port 5000 |
| 3 | Authentication success | Enter the correct credentials | Green `Authenticated and Connected`; server logs success |
| 4 | Authentication rejection | Enter a wrong password | Client logs `Authentication rejected.`; server logs failure |
| 5 | Message transfer | Send ordinary text | Server logs `Message received: …`; client shows the acknowledgement |
| 6 | Sequence | Send three messages | Client sends 1, 2, 3; server reports `Sequence valid: True` |
| 7 | CRC normal | Leave corruption box unticked | CRC PASS on both sides |
| 8 | CRC corruption | Tick corruption box and send | Contents change, received ≠ calculated CRC, CRC FAIL on both sides |
| 9 | Timestamps | Inspect both logs | Sender time in each message; receiver time in the server log and acknowledgement |
| 10 | Acknowledgement | Inspect client log after a send | Sequence, both verification results, receiver timestamp displayed |

A printable tick-box version is [tests/test-plan.md](../tests/test-plan.md).

## Automated protocol test

`tests/protocol_test.py` exercises the server over a real TCP socket. It needs a server already
running locally:

```bash
# Terminal 1 (Ubuntu): start the server
export APP_USERNAME=student
export APP_PASSWORD=lab-demo-pass
python3 src/server/server.py

# Terminal 2 (same machine): run the checks
APP_USERNAME=student APP_PASSWORD=lab-demo-pass python3 tests/protocol_test.py
```

Defaults: `127.0.0.1:5000`, username `student`, password `lab-demo-pass`. Override with
`TEST_HOST`, `TEST_PORT`, `APP_USERNAME` and `APP_PASSWORD` if needed. Each check prints a
`[PASS]` or `[FAIL]` line; the script exits with a non-zero status if any check fails.

Covered by the script: challenge fields, 200 000 iterations, wrong-password rejection, valid
authentication, sequence PASS for numbers 1 and 2, CRC PASS on an intact message, CRC FAIL on a
corrupted message, sequence FAIL on an unexpected number, and acknowledgement fields including the
receiver timestamp.

## Results verified during repository maintenance (30 November 2026)

These checks ran on **one machine over `127.0.0.1`** using the unmodified application files, with a
virtual display for the GUI. They prove the **application behaviour**; they do not prove the
two-VM network layout.

| Test | Result | Evidence |
|---|---|---|
| Automated protocol test (15 checks) | All passed | `[PASS]` lines for each check, script exit status 0 |
| GUI authentication, correct password | Passed | Green status; `Authentication successful.` |
| GUI authentication, wrong password | Passed | Rejected; server logged `Authentication failed.` |
| Messages 1 and 2 | Passed | `Sequence valid: True` on the server |
| CRC32 PASS on an intact message | Passed | Matching received/calculated values; PASS in both logs |
| Deliberate corruption | Passed | Received `185c3732` vs calculated `f17b958c`; FAIL in both logs |
| Acknowledgements and timestamps | Passed | Present in both logs and in the acknowledgement |

Genuine screenshots from this run are in
[`screenshots/`](../screenshots/) and embedded in the root
[README — Screenshots](../README.md#screenshots).

## Results reported from the completed two-VM lab session

These are the author's records of the original lab, not results re-run during documentation work:

- Server received a connection from `192.168.56.10`.
- Authentication succeeded for the lab account.
- Sequence values 1 and 2 were accepted.
- Normal messages produced CRC PASS.
- Deliberate corruption on sequence 3 produced CRC FAIL, as intended.
- Client received server acknowledgements.

## Still pending

- Lab screenshots: topology, the client GUI inside Kali, the server GUI inside Ubuntu, and a full
  test session captured from the two VMs. See the placeholder table in the root README.
- A fresh-install walkthrough on new VMs to confirm that every command in documents 02–08 still
  matches current Kali and Ubuntu releases.
- Verification of persistence instructions (Netplan / `sysctl.conf`) across Ubuntu versions.

## Recording your own results

1. Note the date and the exact VM versions.
2. Copy the relevant log lines (redact any real credentials).
3. Capture screenshots of the actual windows — do not recreate or edit evidence.
4. Save them in the matching `screenshots/` subdirectory and update the README placeholder table.
5. Tick the checklist above only for tests you personally observed.

Next: [14 — Troubleshooting](14-troubleshooting.md).
