# Changelog

All notable changes to this project are documented here. No version tags have been published in
this repository, so entries are grouped by work session rather than by release number. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) conventions.

## [Documentation and repository professionalization] — 2026-11-30

### Added

- A professional README with badges, technology table, Mermaid architecture and protocol diagrams,
  address plan, beginner quick start, documentation navigation, test instructions and security
  guidance.
- `docs/15-glossary.md` with plain-English definitions of TCP, IP address, subnet, gateway,
  namespace, router, authentication, nonce, PBKDF2, hash, checksum, CRC32, sequence number,
  timestamp, acknowledgement and related terms.
- `tests/protocol_test.py`: a standard-library script that exercises authentication, sequence
  validation, CRC32 verification and acknowledgements against a running server. All 15 checks
  passed during verification.
- `CONTRIBUTING.md`, `SECURITY.md` and this changelog.
- Genuine screenshots of the unmodified applications captured during a local verification run:
  `screenshots/client/client-authenticated.png`, `client-crc-pass.png`, `client-crc-fail.png`,
  `screenshots/server/server-crc-pass.png` and `server-crc-fail.png`.

### Changed

- Rewrote all numbered guides in `docs/01`–`docs/14` with numbered procedures, clearly separated
  Kali and Ubuntu commands, expected outputs and troubleshooting tables. Original numbering was
  preserved.
- Expanded the Kali guide with a reproducible namespace/veth/forwarding/firewall procedure, and the
  Ubuntu guide with address, return route and port checks. These rebuild the documented address
  plan and are marked as reconstruction guidance, not a transcript of the original session.
- Clarified that challenge–response protects the password but does not encrypt later traffic, and
  that CRC32 is not a cryptographic integrity mechanism.
- Updated the README and `docs/13-testing-and-results.md` to distinguish locally verified results
  from the originally reported two-VM lab session and from work still pending.

### Verification performed

- `python3 -m py_compile` on both application files and the new test script: passed.
- Automated protocol test against the unmodified server over TCP: 15/15 checks passed.
- GUI end-to-end run on a virtual display: successful authentication, message transmission,
  CRC32 PASS, deliberate corruption and CRC32 FAIL observed on both applications.
- Markdown link and screenshot path checks: passed (see the repository verification record in the
  final work summary).

### Not done

- No screenshots from the two-VM lab were captured; those entries remain explicit placeholders.
- The network configuration was not rebuilt on fresh VMs during documentation work.
- No push to GitHub was performed as part of this work.

## [Initial implementation] — 2026-11-30

- Working TCP client and server (`src/client/client.py`, `src/server/server.py`) with Tkinter GUIs,
  PBKDF2-HMAC-SHA256 challenge–response authentication, sequence numbers, CRC32 error detection,
  UTC timestamps and acknowledgements.
- Two-segment lab topology documented for Kali and Ubuntu, with numbered guides `docs/01`–`docs/14`.
- Diagnostic helpers (`scripts/kali-diagnostics.sh`, `scripts/ubuntu-diagnostics.sh`), a protocol
  test plan, screenshot placeholders and the MIT licence.
