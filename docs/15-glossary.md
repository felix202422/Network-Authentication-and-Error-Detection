# 15. Glossary

Plain-English definitions of the technical terms used throughout this project. Follow the links to
see how each term is applied in the lab.

| Term | Meaning | In this project |
|---|---|---|
| **Acknowledgement (ACK)** | A reply from the receiver confirming that it processed a message. | The server returns a JSON `ack` with the sequence number, both check results and the receive time. See [12](12-timestamps-and-acknowledgements.md). |
| **Authentication** | Verifying that a user or device is who it claims to be. | The client proves knowledge of a shared password with a challenge–response proof. See [09](09-authentication.md). |
| **Checksum** | A short value calculated from data, used to notice changes to that data. | CRC32 is the checksum carried beside every message. See [11](11-crc32-error-detection.md). |
| **CRC32** | Cyclic Redundancy Check, a 32-bit algorithm that detects many accidental changes to data. | `zlib.crc32` computes an eight-hex-character value over a canonical JSON payload. It is not cryptographic. |
| **Gateway** | A device that connects a local network to networks beyond it; the "door" out. | `192.168.56.254` is the client namespace's default gateway on Kali. See [05](05-kali-router-configuration.md). |
| **Hash** | A fixed-length value computed from data; changing the data almost always changes the hash. | PBKDF2 and HMAC both rely on SHA-256 hashing. |
| **HMAC** | Hash-based Message Authentication Code: a way to prove data was produced by someone holding a secret key. | The client's proof is HMAC-SHA256 of the nonce; the server also uses `hmac.compare_digest` for comparisons. |
| **IP address** | A numeric label for a device on an IP network, for example `192.168.57.10`. | The client uses `192.168.56.10`; the server uses `192.168.57.10`. See [04](04-network-topology.md). |
| **iptables** | The Linux command-line tool for configuring firewall rules. | Two narrow FORWARD rules allow only traffic between the two lab segments. |
| **JSON** | JavaScript Object Notation: a lightweight text format for structured data. | Every frame exchanged over TCP is a single line of JSON. |
| **Namespace (network namespace)** | An isolated copy of the network stack: its own interfaces, addresses and routes. | `clientA` is a namespace on Kali where the client runs. |
| **NAT** | Network Address Translation: rewriting addresses so a guest can share the host's internet connection. | The VMs' first adapters use NAT for updates; the lab does not use them. See [03](03-virtual-machine-setup.md). |
| **Nonce** | A "number used once" — random data used to make a cryptographic exchange unique. | The server sends a fresh nonce each connection; the client's proof is computed over it. |
| **PBKDF2** | Password-Based Key Derivation Function 2: stretches a password with a salt and many iterations to make guessing expensive. | Both sides derive a key with PBKDF2-HMAC-SHA256 and 200 000 iterations. |
| **Router** | A device that forwards packets between different networks. | Kali routes between the client segment and the server segment. See [05](05-kali-router-configuration.md). |
| **Salt** | Random data combined with a password before derivation, so identical passwords produce different keys. | The server sends a new 16-byte salt with every challenge. |
| **Sequence number** | A counter attached to messages so the receiver can check ordering and state. | Starts at 1 and increases for each message. See [10](10-sequence-numbers.md). |
| **Subnet** | A smaller, logically separate range of IP addresses inside a larger network. | The lab uses `192.168.56.0/24` and `192.168.57.0/24`. |
| **TCP** | Transmission Control Protocol: a reliable, ordered, connection-oriented way to send bytes across an IP network. | One persistent TCP connection carries all authentication and message traffic on port 5000. |
| **Timestamp** | A recorded point in time. | UTC ISO 8601 timestamps appear in logs, messages and acknowledgements. See [12](12-timestamps-and-acknowledgements.md). |
| **TLS** | Transport Layer Security: the cryptographic protocol behind HTTPS that encrypts and authenticates connections. | **Not used** in this educational application; recommended for real deployments. |
| **veth pair** | A pair of virtual Ethernet interfaces that act like a cable, often used to connect a namespace to a host. | `veth-client` ↔ `veth-host` forms segment 1 in Kali. |
| **GUI** | Graphical User Interface — a window with buttons, fields and text you interact with using a mouse. | Both applications use Tkinter GUIs. |

## Related concepts worth knowing

- **CRC32 vs. MAC:** CRC32 detects mostly accidental errors; a keyed MAC detects forgery. The
  project uses CRC32 only for teaching error detection.
- **Ordering vs. timing:** TCP and sequence numbers establish order; timestamps only describe when
  events happened and do not prove order if clocks differ.
- **Authentication vs. encryption:** proving who you are does not hide what you say. This project's
  post-authentication messages are still readable on the wire.

For more background, start again at [01 — Project overview](01-project-overview.md) or return to
the [README](../README.md).
