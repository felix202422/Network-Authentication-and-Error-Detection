# 1. Project overview

## Objective

Build a desktop TCP client–server application that communicates across two routed IPv4 subnets and
demonstrates five ideas in one working system:

1. **Authentication** — proving identity before any data is exchanged.
2. **Sequence numbers** — noticing unexpected message order or state.
3. **Error detection** — noticing a payload that changed in transit (CRC32).
4. **Timestamps** — recording when each side handled a message (UTC).
5. **Acknowledgements** — confirming receipt back to the sender.

## Learning outcomes

After completing this project you will be able to:

- Explain what hosts, routers, subnets and gateways do.
- Build two virtual networks and route traffic between them with a Linux machine.
- Create and use a Linux network namespace.
- Enable IPv4 forwarding and write narrowly scoped firewall rules.
- Explain a simple application protocol: message framing, fields and validation.
- Interpret authentication, sequence, CRC32, timestamp and acknowledgement results in a live log.

## The two applications

| Program | Runs on | Role |
|---|---|---|
| `src/client/client.py` | Kali Linux, inside the `clientA` namespace | Connects, authenticates, sends numbered messages, displays the server's replies |
| `src/server/server.py` | Ubuntu | Listens on TCP port 5000, authenticates clients, validates messages, acknowledges them |

Both programs are Tkinter applications with a scrolling log, so every step of the protocol is
visible while it happens.

## Message flow

1. The client opens a TCP connection to the server at `192.168.57.10:5000`.
2. The server immediately sends a **challenge**: a random salt, a random nonce, and the PBKDF2
   iteration count.
3. The client derives a key from the password it was given and the received salt, then computes an
   HMAC-SHA256 proof over the nonce. It sends back the username and the proof — **not** the
   password.
4. The server derives the same key from its configured password, recomputes the expected proof, and
   compares the two in constant time. It returns the authentication result.
5. If authentication succeeded, the client sends JSON message frames containing a sequence number,
   a sender timestamp, the message text and a CRC32 checksum.
6. The server recomputes the CRC32, checks the sequence number against the value it expects,
   stamps the receive time, logs everything, and returns an acknowledgement with both check results
   and the receiver timestamp.

Steps 5 and 6 repeat for every message.

## Before you start

Read [02 — System requirements](02-system-requirements.md) next. The remaining documents walk
through the environment from a fresh installation to a full test session.

This is an educational demonstration. Its limits are described honestly in the root
[README — Security considerations](../README.md#security-considerations).
