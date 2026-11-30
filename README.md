# Network Authentication and Error Detection System

![Python 3](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Tkinter GUI](https://img.shields.io/badge/GUI-Tkinter-007A33)
![TCP/IP](https://img.shields.io/badge/Transport-TCP%2FIP-00548F)
![Kali Linux](https://img.shields.io/badge/Client-Kali%20Linux-557C94?logo=kalilinux&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Server-Ubuntu-E95420?logo=ubuntu&logoColor=white)
![VirtualBox](https://img.shields.io/badge/Virtualization-VirtualBox-183A61?logo=virtualbox&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

A desktop client–server application that demonstrates, in one small lab, how a network service
**authenticates a user without receiving the password itself**, and how a receiver
**detects corrupted messages** with sequence numbers, CRC32 checksums, timestamps and
acknowledgements.

The lab runs on two virtual machines: a **Kali Linux** machine that hosts the client and acts as a
router between two network segments, and an **Ubuntu** machine that runs the server. Both
applications have a graphical interface built with Python's Tkinter toolkit.

> **Educational prototype.** It is designed for learning and demonstration, not for securing real
> traffic. See [Security considerations](#security-considerations) before using anything from this
> project elsewhere.

## Table of contents

- [Introduction](#introduction)
- [Main features](#main-features)
- [System architecture](#system-architecture)
- [Network topology](#network-topology)
- [Screenshots](#screenshots)
- [Technology stack](#technology-stack)
- [Installation and quick start](#installation-and-quick-start)
- [Documentation navigation](#documentation-navigation)
- [Testing and results](#testing-and-results)
- [Security considerations](#security-considerations)
- [Contributing, licence and acknowledgements](#contributing-licence-and-acknowledgements)

---

## Introduction

### What the project does

Two programs talk to each other across a network:

- The **server** (`src/server/server.py`, running on Ubuntu) waits for connections on TCP port
  5000. When a client connects, it challenges the client to prove that it knows a shared password.
  After successful authentication it receives messages, checks them, and replies with an
  acknowledgement.
- The **client** (`src/client/client.py`, running on Kali) connects to the server, answers the
  authentication challenge, and then sends numbered messages. After every message it shows the
  server's verdict: was the sequence number correct, did the checksum match, and when did the
  server receive the message?

Both programs display their work in a live log window, so you can watch the whole protocol happen
in real time.

### Why network authentication matters

A service on a network cannot see the person using it. Authentication is how the service verifies
*who* is connecting. Sending a password in clear text is unsafe, because anyone who can observe the
traffic learns it. This project therefore uses a **challenge–response** design: the server sends a
random challenge, the client derives a cryptographic proof from the password and that challenge,
and only the proof crosses the network. The password itself never appears in the traffic.

### Why error detection matters

Networks are usually reliable, but data can still arrive damaged, duplicated, delayed, or out of
order — and applications must notice. This project adds three independent checks to every message:

1. a **sequence number**, so the receiver notices unexpected ordering or state;
2. a **CRC32 checksum**, so the receiver notices a payload that changed in transit;
3. **timestamps and acknowledgements**, so both sides can see when a message was sent, received,
   and confirmed.

You can deliberately corrupt a message from the client's checkbox and watch the CRC32 check fail —
that is the point of the exercise.

### How the two virtual machines communicate

The Kali virtual machine sits **between** two networks. The client runs inside a Linux *network
namespace* on the left-hand network, the Ubuntu server sits on the right-hand network, and the Kali
machine routes packets from one to the other. The applications only ever speak TCP to each other;
all routing, addressing and firewall work is done by the operating systems. The full address plan
is in the [network topology](#network-topology) section.

---

## Main features

All features below are implemented in `src/client/client.py` and `src/server/server.py`.

| Feature | What it does in this project |
|---|---|
| **Challenge–response authentication** | Server sends a random salt and nonce; the client returns an HMAC-SHA256 proof. The password itself is never transmitted. |
| **PBKDF2-HMAC-SHA256 key derivation** | Both sides stretch the password into a 256-bit key using the shared salt and 200 000 iterations, so an eavesdropper cannot reverse the proof easily. |
| **Constant-time comparison** | The server compares proofs and checksums with `hmac.compare_digest` to avoid timing side channels. |
| **TCP communication** | Client and server exchange newline-delimited JSON objects over one persistent TCP connection. |
| **Message sequence numbers** | The client starts at 1 and increments per message; the server verifies each number against its expected value. |
| **CRC32 error detection** | The sender checksums a canonical form of the payload; the server recomputes it and reports `PASS` or `FAIL`. |
| **Deliberate corruption (testing)** | A checkbox in the client GUI alters the payload *after* the checksum is calculated, so you can demonstrate a detected error. |
| **Sender and receiver timestamps** | Both sides stamp every message with a UTC ISO 8601 time. |
| **Server acknowledgements** | After each message the server returns an acknowledgement carrying the sequence number, both check results, and the receive time. |
| **GUI client and server** | Tkinter desktop windows with a connection form, controls, and a scrolling timestamped log on both ends. |

---

## System architecture

```mermaid
flowchart LR
    subgraph KALI["Kali Linux VM - client environment and router"]
        direction TB
        subgraph NS["Network namespace: clientA"]
            CLIENT["Client GUI<br/>src/client/client.py<br/>192.168.56.10"]
        end
        GW["Kali veth-host interface<br/>192.168.56.254<br/>default gateway for clientA"]
        ROUTER["Router role<br/>IPv4 forwarding + iptables FORWARD rules"]
        RTRIF["Kali lab interface<br/>192.168.57.1"]
        CLIENT ---|"veth pair<br/>segment 1: 192.168.56.0/24"| GW
        GW --- ROUTER
        ROUTER --- RTRIF
    end

    subgraph UBUNTU["Ubuntu VM - server environment"]
        SRV["Server GUI<br/>src/server/server.py<br/>192.168.57.10 TCP port 5000"]
    end

    RTRIF <-->|"segment 2: 192.168.57.0/24<br/>TCP connection"| SRV
```

**Reading the diagram, step by step:**

1. The **client GUI** runs inside the `clientA` network namespace with the address `192.168.56.10`.
   A namespace is a private network stack: the client has its own addresses and routes, isolated
   from the rest of the Kali machine.
2. A virtual cable (a *veth* pair) connects that namespace to the Kali host interface
   `veth-host` (`192.168.56.254`). This is **segment 1**, the client network `192.168.56.0/24`.
   `192.168.56.254` is the client's default gateway.
3. Kali performs the **router** role: IPv4 forwarding plus narrowly scoped firewall rules allow
   packets to pass between segment 1 and segment 2.
4. Kali's lab interface (`192.168.57.1`) faces **segment 2**, the server network
   `192.168.57.0/24`, where the Ubuntu server's lab interface (`192.168.57.10`) listens.
5. The client opens one **TCP connection** to `192.168.57.10:5000` and everything —
   authentication, messages, acknowledgements — travels over that connection.

The protocol itself, frame by frame:

```mermaid
sequenceDiagram
    participant C as Kali client
    participant S as Ubuntu server
    C->>S: TCP connect to 192.168.57.10 port 5000
    S->>C: challenge with salt, nonce, iterations
    Note over C: Derive key with PBKDF2-HMAC-SHA256<br/>Compute HMAC-SHA256 proof of the nonce
    C->>S: username and proof
    S->>C: authentication result (success or failure)
    loop For every application message
        C->>S: sequence, sender timestamp, message, crc32
        Note over S: Check sequence number<br/>Recompute and compare CRC32<br/>Stamp receive time
        S->>C: acknowledgement with sequence, checks, receiver timestamp
    end
```

---

## Network topology

### Tested address plan

| Component | Address | Purpose |
|---|---|---|
| Kali namespace `clientA` | `192.168.56.10` | Where the client application originates its connection |
| Kali `veth-host` interface | `192.168.56.254` | Default gateway for `clientA`; entrance to the router |
| Kali router-side interface | `192.168.57.1` | Kali's address on the server-side segment |
| Ubuntu server lab interface | `192.168.57.10` | Address the client connects to |
| Application TCP port | `5000` | Port the server listens on (`0.0.0.0:5000`) |

Interface names in the tested lab were `veth-host` and `vboxnet1` on Kali, and `enp0s8`
(`192.168.57.10`) plus `enp0s3` (`10.0.2.15`, NAT) on Ubuntu. **Interface names differ between
installations** — always confirm them with `ip -br addr` before using an interface-specific
command.

### Logical path of one message

```text
clientA 192.168.56.10          client application
        |                       (segment 1: 192.168.56.0/24)
Kali veth-host 192.168.56.254   client's default gateway
        |
Kali router                     IPv4 forwarding + iptables FORWARD rules
        |
Kali router-side 192.168.57.1   (segment 2: 192.168.57.0/24)
        |
Ubuntu enp0s8 192.168.57.10     server's lab interface
        |
TCP server 0.0.0.0:5000         server application
```

The server also needs a return route so replies can find their way back:

```text
192.168.56.0/24 via 192.168.57.1 dev enp0s8
```

Full command-by-command setup for both machines is in
[docs/05-kali-router-configuration.md](docs/05-kali-router-configuration.md) and
[docs/06-ubuntu-network-configuration.md](docs/06-ubuntu-network-configuration.md).

---

## Screenshots

### Captured from a verification run

These images are **genuine screenshots of the unmodified applications**, captured on
30 November 2026 while running `server.py` and `client.py` on a single machine with a virtual
display, connected over `127.0.0.1`. They show how the interface behaves; screenshots taken inside
the two-VM lab are listed as placeholders below.

**Successful authentication** — client turns green after the proof is accepted:

![Client authenticated](screenshots/client/client-authenticated.png)

**Successful message transmission with CRC32 PASS** — sequence 1, matching checksums, both
timestamps, and the server's acknowledgement:

![Client CRC32 PASS](screenshots/client/client-crc-pass.png)

![Server CRC32 PASS](screenshots/server/server-crc-pass.png)

**Deliberate corruption with CRC32 FAIL** — the corruption checkbox changed the payload after the
checksum was calculated, so the server's recomputed value (`f17b958c`) differs from the received
one (`185c3732`):

![Client CRC32 FAIL](screenshots/client/client-crc-fail.png)

![Server CRC32 FAIL](screenshots/server/server-crc-fail.png)

### Placeholders — screenshots from the two-VM lab still to be added

The following screenshots have **not been captured yet**. No image is embedded for them, so there
are no broken links. To complete this section, capture them on your own VMs, save them at the path
shown, and embed them with standard Markdown image syntax using that relative path.

| Screenshot | Planned file | Status |
|---|---|---|
| Lab network topology (VirtualBox or diagram) | `screenshots/network/topology.png` | Placeholder — not captured |
| Kali client GUI inside the Kali desktop | `screenshots/client/kali-client-gui.png` | Placeholder — not captured |
| Ubuntu server GUI inside the Ubuntu desktop | `screenshots/server/ubuntu-server-gui.png` | Placeholder — not captured |
| Successful authentication in the lab | `screenshots/test-results/lab-auth-success.png` | Placeholder — not captured |
| Successful message transmission in the lab | `screenshots/test-results/lab-message-success.png` | Placeholder — not captured |
| CRC32 PASS in the lab | `screenshots/test-results/lab-crc-pass.png` | Placeholder — not captured |
| Corrupted message and CRC32 FAIL in the lab | `screenshots/test-results/lab-corruption-fail.png` | Placeholder — not captured |

Never commit a screenshot you did not actually observe, and never commit real passwords.

---

## Technology stack

| Technology | Role in this project |
|---|---|
| **Python 3** | The only programming language used. Both applications run on Python 3 with the standard library — no third-party packages are required. |
| **Tkinter** | Python's standard GUI toolkit. It builds the client and server windows, buttons, forms and scrolling logs. Provided by the OS package `python3-tk`. |
| **TCP/IP** | The transport underneath everything. The client opens one TCP connection to port 5000; TCP provides ordering, retransmission and flow control. |
| **Linux** | Both endpoints run on Linux, which supplies namespaces, interfaces, routes, forwarding and firewall tools. |
| **Kali Linux** | Hosts the client and doubles as the router between the two lab segments. |
| **Ubuntu** | Hosts the server application on the second lab segment. |
| **PBKDF2-HMAC-SHA256** | Password-based key derivation function used to stretch the password with a salt and 200 000 iterations into an authentication key. |
| **HMAC-SHA256** | Produces the proof the client sends in response to the server's challenge, and is used for constant-time comparisons. |
| **CRC32** | Cyclic redundancy check used to detect accidental corruption of message payloads (`zlib.crc32`). |
| **JSON over newline-delimited frames** | The simple application-layer message format exchanged by client and server. |
| **VirtualBox** | Hypervisor used to build the two virtual machines and the lab networks. Any equivalent hypervisor works. |
| **Git and GitHub** | Version control and hosting for the project. |

---

## Installation and quick start

### 1. Prerequisites

On the **host computer**:

- A machine capable of running two virtual machines at once.
- [VirtualBox](https://www.virtualbox.org/) (or a similar hypervisor).
- [Git](https://git-scm.com/).

Virtual machines to create (details in
[docs/03-virtual-machine-setup.md](docs/03-virtual-machine-setup.md)):

- One **Kali Linux** VM — client + router.
- One **Ubuntu** VM — server.

### 2. Clone the repository

Run this on **both VMs** (they each need the code):

```bash
git clone https://github.com/felix202422/Network-Authentication-and-Error-Detection.git
cd Network-Authentication-and-Error-Detection
```

> `git clone` copies the repository from GitHub into a new folder; `cd` moves you into it. All
> later commands assume you are in this folder.

### 3. Install dependencies

There are no Python packages to install — `requirements.txt` exists only to document that the
project uses the standard library. You only need Python 3 with Tkinter and Git.

**On Ubuntu:**

```bash
sudo apt update
sudo apt install -y python3 python3-tk git
```

**On Kali:**

```bash
sudo apt update
sudo apt install -y python3 python3-tk git
```

> `apt` is Ubuntu's and Kali's package manager. `python3-tk` installs Tkinter, which is packaged
> separately from Python on Debian-based systems.

Verify on **both** machines:

```bash
python3 --version      # any Python 3.x is fine
python3 -m tkinter     # a small test window must open; close it to continue
```

### 4. Configure the network

The two applications can only reach each other after the lab network is built. Follow these four
guides in order — each one explains every command and its expected output:

1. [docs/04-network-topology.md](docs/04-network-topology.md) — the address plan
2. [docs/05-kali-router-configuration.md](docs/05-kali-router-configuration.md) — namespace,
   forwarding and firewall on Kali
3. [docs/06-ubuntu-network-configuration.md](docs/06-ubuntu-network-configuration.md) — address and
   return route on Ubuntu
4. [docs/07-network-testing.md](docs/07-network-testing.md) — ping tests that prove connectivity

Quick check: from the Kali client namespace, `ping 192.168.57.10` must succeed before you start
the applications.

### 5. Start the server (Ubuntu VM)

The server refuses to start without an account configuration, which is passed as environment
variables so that no password is ever stored in the repository.

```bash
cd Network-Authentication-and-Error-Detection

export APP_USERNAME='student'
export APP_PASSWORD='choose-a-new-lab-only-password'

python3 src/server/server.py
```

Line by line:

1. `cd …` — enter the repository folder.
2. `export APP_USERNAME=…` — the username the client must present (use `student` to match the
   client's default).
3. `export APP_PASSWORD=…` — the lab-only password the client must know. Invent a new one; never
   reuse a real password and never commit it.
4. `python3 src/server/server.py` — launches the server window.

`export` only affects the current terminal window. You must set the variables again in every new
terminal before starting the server. `APP_PORT` is optional and defaults to `5000`.

**Expected result:** the server window shows `Status: Listening on TCP port 5000` in green and logs
`Server listening on 0.0.0.0:5000`.

### 6. Start the client (Kali VM)

The client must run **inside the `clientA` network namespace**, so that its traffic comes from
`192.168.56.10`. A namespace does not automatically inherit your desktop's display permissions, so
pass `DISPLAY` and `XAUTHORITY` from your logged-in desktop session:

```bash
cd Network-Authentication-and-Error-Detection

sudo ip netns exec clientA env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" python3 src/client/client.py
```

Line by line:

1. `cd …` — enter the repository folder.
2. `sudo` — running inside a namespace needs root privileges.
3. `ip netns exec clientA …` — run the following command inside the namespace `clientA`.
4. `env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" …` — forward your desktop display variables so
   the GUI window can open.
5. `python3 src/client/client.py` — launches the client window.

**Expected result:** the client window opens with `Status: Disconnected` in red.

> Do not disable X access control (`xhost +`) to make the window appear. If it does not open, see
> [docs/14-troubleshooting.md](docs/14-troubleshooting.md).

### 7. Connect the two applications

1. In the client window, confirm **Server IP** `192.168.57.10` and **Port** `5000`.
2. Enter the **Username** (`student`) and the **Password** you set in `APP_PASSWORD`.
3. Click **Authenticate and Connect**.
4. Wait for `Status: Authenticated and Connected` in green and the log line
   `Authentication successful.`
5. Type a message and click **Send Message**.
6. Watch both logs: the client reports `Sequence verification: PASS` and `CRC verification: PASS`;
   the server reports `Message received`, `Sequence valid: True` and `CRC verification: PASS`.
7. Tick **Simulate transmission corruption**, send another message, and watch the CRC check report
   `FAIL` on both sides.

If anything fails, go to [docs/14-troubleshooting.md](docs/14-troubleshooting.md).

---

## Documentation navigation

All documentation lives in [`docs/`](docs/) and is numbered so you can read it from start to
finish.

### Getting started

| Document | What it covers |
|---|---|
| [01 — Project overview](docs/01-project-overview.md) | Objective, learning outcomes and the message flow |
| [02 — System requirements](docs/02-system-requirements.md) | Hardware, software and the first verification commands |
| [03 — Virtual machine setup](docs/03-virtual-machine-setup.md) | Creating and wiring the Kali and Ubuntu VMs |

### Network configuration

| Document | What it covers |
|---|---|
| [04 — Network topology](docs/04-network-topology.md) | The address plan and the logical path of a packet |
| [05 — Kali router configuration](docs/05-kali-router-configuration.md) | Namespace, veth pair, forwarding and firewall rules |
| [06 — Ubuntu network configuration](docs/06-ubuntu-network-configuration.md) | Lab interface address and the return route |
| [07 — Network connectivity testing](docs/07-network-testing.md) | Ping and routing checks that prove the path works |

### Application setup

| Document | What it covers |
|---|---|
| [08 — Application setup and run](docs/08-application-setup-and-run.md) | Starting the server and client, and connecting them |

### Technical concepts

| Document | What it covers |
|---|---|
| [09 — Authentication](docs/09-authentication.md) | The challenge–response exchange, step by step |
| [10 — Sequence numbers](docs/10-sequence-numbers.md) | How message ordering is tracked and checked |
| [11 — CRC32 error detection](docs/11-crc32-error-detection.md) | Checksums, canonical JSON and the corruption demo |
| [12 — Timestamps and acknowledgements](docs/12-timestamps-and-acknowledgements.md) | UTC stamps and the acknowledgement frame |
| [15 — Glossary](docs/15-glossary.md) | Definitions of every technical term used in the project |

### Testing and troubleshooting

| Document | What it covers |
|---|---|
| [13 — Testing and results](docs/13-testing-and-results.md) | The test checklist and recorded results |
| [14 — Troubleshooting](docs/14-troubleshooting.md) | Symptom → cause → fix for common problems |
| [Protocol test plan](tests/test-plan.md) | Tick-box checklist for a full lab session |
| [Automated protocol test](tests/protocol_test.py) | Script that verifies the server protocol over TCP |

### Repository utilities

| File | What it does |
|---|---|
| [scripts/kali-diagnostics.sh](scripts/kali-diagnostics.sh) | Prints interfaces, routes, forwarding, firewall and namespace state on Kali |
| [scripts/ubuntu-diagnostics.sh](scripts/ubuntu-diagnostics.sh) | Prints interfaces, routes, the return route and the listening port on Ubuntu |

---

## Testing and results

### How to reproduce each test

Run the server on Ubuntu first (step 5 above), then the client on Kali (step 6 above).

1. **Successful authentication** — enter the correct username and password and click
   *Authenticate and Connect*. Expected: green `Authenticated and Connected`, log line
   `Authentication successful.`, server logs `Authentication successful for <username>`.
2. **Rejected authentication** — enter a wrong password and connect. Expected: client logs
   `Authentication rejected.`; server logs `Authentication failed.` and closes the connection.
3. **Valid message transmission** — send any text. Expected: server logs `Message received: …`
   and replies with an acknowledgement the client displays.
4. **Correct sequence processing** — send three messages in a row. Expected: client sends
   sequence 1, 2, 3; server logs `Sequence valid: True` for each.
5. **CRC32 PASS** — send a message with the corruption box unticked. Expected: server logs
   `Received CRC32` equal to `Calculated CRC32` and `CRC verification: PASS`; the client shows
   `CRC verification: PASS`.
6. **Deliberate corruption → CRC32 FAIL** — tick *Simulate transmission corruption* and send.
   Expected: the transmitted message gains a `[CORRUPTED]` suffix, the server logs different
   received and calculated CRC32 values and `CRC verification: FAIL`; the client shows
   `CRC verification: FAIL`.
7. **Acknowledgements and timestamps** — after each send, check both logs for a sender timestamp
   (client), a receiver timestamp (server and acknowledgement), and the acknowledgement lines
   `Server acknowledgement for sequence N`.

A convenient tick-box version is [tests/test-plan.md](tests/test-plan.md), and a scripted version
is [tests/protocol_test.py](tests/protocol_test.py):

```bash
# Terminal on Ubuntu, after starting the server with APP_USERNAME / APP_PASSWORD:
python3 tests/protocol_test.py
```

The script connects to `127.0.0.1:5000` (override with `TEST_HOST`, `TEST_PORT`, `APP_USERNAME`,
`APP_PASSWORD`), then checks: challenge contents, rejected wrong password, accepted correct
password, sequence PASS, CRC PASS, CRC FAIL under corruption, and the acknowledgement fields.
It prints one `[PASS]`/`[FAIL]` line per check and exits non-zero on failure.

### Recorded results

**Verified during repository maintenance (30 November 2026):**

| Check | Result |
|---|---|
| Automated protocol test against the unmodified `server.py` (15 checks) | All passed |
| GUI authentication, correct password | Passed — green status on the client |
| GUI authentication, wrong password | Passed — rejected, connection closed |
| Message with sequence 1 and 2 | Passed — `Sequence valid: True` on the server |
| CRC32 on an intact message | Passed — `CRC verification: PASS` on both sides |
| Deliberate corruption (checkbox) | Passed — received `185c3732` vs calculated `f17b958c`, `CRC verification: FAIL` |
| Acknowledgement, sender and receiver timestamps | Passed — present in both logs |

These checks ran on a single machine over `127.0.0.1`, so they prove the **application logic**, not
the two-VM routing. The screenshots in the [Screenshots](#screenshots) section come from this run.

**Reported from the completed two-VM lab session (author's record):**

- Server received a connection from `192.168.56.10`.
- Authentication succeeded for the lab account.
- Sequence values 1 and 2 were accepted.
- Normal messages produced CRC PASS; the deliberate corruption test on sequence 3 produced
  CRC FAIL, as intended.
- Client received server acknowledgements.

**Not yet performed / pending:**

- Screenshots of the lab environment itself — see the
  [placeholder table](#placeholders--screenshots-from-the-two-vm-lab-still-to-be-added).
- Re-running the checklist on a fresh VM installation to confirm the documentation end to end.

Do not mark a test as passed unless you observed it yourself.

---

## Security considerations

This project is a teaching tool. Read this section honestly before reusing any part of it.

- **CRC32 is not security.** It detects *accidental* corruption. Anyone who can modify a message
  can also recompute the checksum, so CRC32 does not protect against deliberate tampering. For
  that you need a cryptographic message authentication code (MAC) or authenticated encryption.
- **TCP does not encrypt.** The application sends plain JSON over TCP. Anyone able to observe the
  network can read every message, including the authentication exchange.
- **No TLS in this application.** The project does not use TLS/SSL anywhere. Adding TLS (for
  example with Python's `ssl` module) is the single most valuable future improvement.
- **Challenge–response protects the password, not the session.** The password itself is never sent,
  and PBKDF2 with 200 000 iterations makes offline guessing expensive — but the messages *after*
  authentication remain readable and modifiable.
- **Credentials come from environment variables.** The server reads `APP_USERNAME` and
  `APP_PASSWORD`; nothing sensitive is hard-coded, and `.env.example` contains only placeholders.
- **Never publish real passwords or secrets.** Use lab-only accounts, keep `.env` out of Git (it is
  ignored by `.gitignore`), and never paste credentials into issues, commits or screenshots.
- **Future improvements:** TLS for transport encryption, a keyed MAC (HMAC with a session key) or
  AEAD for integrity, rate limiting on authentication attempts, and hashed password storage on the
  server.

See [SECURITY.md](SECURITY.md) for the full policy.

---

## Contributing, licence and acknowledgements

### Contributing

Contributions are welcome — bug reports, documentation fixes, tests and small improvements.
Please read [CONTRIBUTING.md](CONTRIBUTING.md) first; it explains the branching workflow, coding
style, and how to run the checks before opening a pull request.

### Reporting issues

Open a GitHub issue and include:

- what you expected, what happened instead, and the exact commands you ran;
- your environment (host OS, VirtualBox version, Kali and Ubuntu versions);
- relevant log excerpts — **redact passwords and tokens first**.

Security-related reports go to [SECURITY.md](SECURITY.md) instead of a public issue.

### Licence

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Felix Ditrick Haule.

### Acknowledgements

- The Python and Tkinter communities for documentation and examples of socket programming and GUI
  development.
- The Kali Linux, Ubuntu and VirtualBox projects, which make this kind of network lab possible for
  students.
- [Shields.io](https://shields.io/) and [Simple Icons](https://simpleicons.org/) for the badges
  used at the top of this README.
