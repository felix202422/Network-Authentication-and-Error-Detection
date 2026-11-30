# 14. Troubleshooting

## Client cannot reach Ubuntu
Check namespace address/gateway, Kali forwarding, firewall rules, Ubuntu lab address, and Ubuntu return route.

## Connection refused
The host may be reachable but no process is listening on the destination TCP port. Confirm the server GUI is running and listening on port 5000, bound to `0.0.0.0`.

## GUI does not open inside namespace
A namespace does not automatically inherit the desktop display authorization. Pass the active session's `DISPLAY` and `XAUTHORITY` values to the namespace process. Do not disable display access control globally.

## CRC fails unexpectedly
If corruption simulation is enabled, CRC FAIL is expected. Otherwise, compare the exact payload sent and received and confirm both sides use identical canonical JSON serialization.

## Sequence fails
Check that both sides agree on sequence initialization and increment behavior. Restart both ends for a clean session if protocol state is out of sync.

## Authentication fails
Check username, locally configured server password, salt/nonce encoding, PBKDF2 iteration count, and HMAC input encoding. Never print or commit the password while debugging.
