# Network Authentication and Error Detection

A Python TCP client-server lab demonstrating challenge-response authentication, sequence-number tracking, CRC32 error detection, UTC timestamps, and acknowledgements across two routed virtual networks using Kali Linux and Ubuntu.

## Features

- PBKDF2-HMAC-SHA256 key derivation and HMAC-SHA256 nonce proof.
- TCP communication using newline-delimited JSON.
- Application-level sequence-number checks.
- CRC32 checksum verification and deliberate corruption demonstration.
- Sender and receiver UTC timestamps.
- Server acknowledgements.
- Separate Tkinter desktop GUIs.

## Tested lab topology

| Node/interface | Address | Purpose |
|---|---|---|
| Kali namespace `clientA` | `192.168.56.10/24` | Client endpoint |
| Kali `veth-host` | `192.168.56.254/24` | Client gateway |
| Kali `vboxnet1` | `192.168.57.1/24` | Router toward Ubuntu |
| Ubuntu `enp0s8` | `192.168.57.10/24` | Server-side lab NIC |
| Ubuntu `enp0s3` | `10.0.2.15/24` | NAT-facing NIC in the tested setup |

```text
clientA 192.168.56.10
        |
Kali veth-host 192.168.56.254
        |
Kali router (IPv4 forwarding)
        |
Kali vboxnet1 192.168.57.1
        |
Ubuntu enp0s8 192.168.57.10
        |
TCP server :5000
```

## Repository structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── .env.example
├── src/
│   ├── client/client.py
│   └── server/server.py
├── docs/
│   ├── 01-project-overview.md
│   ├── 02-system-requirements.md
│   ├── 03-virtual-machine-setup.md
│   ├── 04-network-topology.md
│   ├── 05-kali-router-configuration.md
│   ├── 06-ubuntu-network-configuration.md
│   ├── 07-network-testing.md
│   ├── 08-application-setup-and-run.md
│   ├── 09-authentication.md
│   ├── 10-sequence-numbers.md
│   ├── 11-crc32-error-detection.md
│   ├── 12-timestamps-and-acknowledgements.md
│   ├── 13-testing-and-results.md
│   └── 14-troubleshooting.md
├── scripts/
│   ├── kali-diagnostics.sh
│   └── ubuntu-diagnostics.sh
├── tests/test-plan.md
└── screenshots/
    ├── client/
    ├── network/
    ├── server/
    └── test-results/
```

## Requirements

- Kali Linux and Ubuntu virtual machines.
- VirtualBox or equivalent hypervisor.
- Python 3 and Tkinter on both VMs.
- Two isolated lab subnets with Kali routing between them.

See the numbered guides in `docs/` for the full process, from VM preparation to verification.

## Run the application

On Ubuntu, set a private lab-only account in the shell, then launch the server:

```bash
export APP_USERNAME='student'
export APP_PASSWORD='choose-a-new-lab-only-password'
python3 src/server/server.py
```

On Kali, run the client inside the `clientA` network namespace. Use the active desktop session's `DISPLAY` and `XAUTHORITY` values:

```bash
sudo ip netns exec clientA env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" python3 src/client/client.py
```

Enter the same username and password in the client GUI. Never commit real credentials.

## Security limitations

This is an educational prototype, not a production-secure messaging application.

- Challenge-response authentication avoids sending the password itself in the authentication proof, but the TCP application traffic is **not encrypted**.
- CRC32 detects accidental changes; it is not a cryptographic integrity mechanism and does not stop an attacker from changing data and recomputing the checksum.
- The project should use TLS and a well-reviewed authenticated protocol before any real-world deployment.
- The server account is configured using environment variables rather than hardcoded in the repository.

## Test evidence

The lab run observed a connection from `192.168.56.10`, successful authentication, valid sequence numbers 1 and 2, CRC PASS for normal messages, and CRC FAIL when deliberate corruption was enabled on sequence 3. Add your own genuine screenshots to `screenshots/`.

## License

MIT. See `LICENSE`.
