# 11. CRC32 error detection

The sender calculates CRC32 over a canonical JSON representation of the message payload. The server calculates CRC32 over the received payload and compares the result.

- Matching values: the CRC check did not detect a change.
- Different values: the received payload differs from the data represented by the sender's checksum.

## Deliberate corruption
The client GUI has a testing checkbox. When enabled, the client changes the transmitted message after calculating the checksum. The server should then report CRC verification `FAIL`. This is the expected result of the demonstration.

CRC32 is for accidental error detection, not cryptographic integrity. An attacker can modify a message and calculate a new CRC. Use a cryptographic MAC or authenticated encryption for security-sensitive integrity.
