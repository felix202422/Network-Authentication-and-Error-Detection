# 1. Project overview

## Objective
Create a desktop TCP client-server application that communicates across two routed IPv4 subnets. The application demonstrates authentication, sequence numbers, error detection, timestamps, and acknowledgements.

## Learning outcomes
- Explain hosts, routers, subnets, and gateways.
- Configure virtual networks and route between them.
- Use a Linux network namespace.
- Enable IPv4 forwarding and configure narrowly scoped firewall rules.
- Explain a TCP application protocol and its message framing.
- Interpret authentication, sequence, CRC, timestamp, and acknowledgement results.

## Message flow
1. Client connects to the server over TCP.
2. Server sends a random salt, nonce, and PBKDF2 iteration count.
3. Client derives a key locally and sends an HMAC-SHA256 proof.
4. Server verifies the proof and returns the authentication result.
5. Client sends JSON message frames with sequence number, sender timestamp, payload, and CRC32.
6. Server recalculates CRC32, checks sequence, records receive time, and acknowledges the message.

This is an educational demonstration. Read the security limitations in the root README.
