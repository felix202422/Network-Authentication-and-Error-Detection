# 12. Timestamps and acknowledgements

The client records a sender timestamp when constructing a message. The server records a receiver timestamp when processing it. Both use UTC ISO 8601 timestamps.

The server replies with an acknowledgement containing:
- the received sequence number;
- whether the sequence number was valid;
- whether CRC32 verification passed;
- the receiver timestamp.

Timestamps help describe message timing, but clocks on different VMs may not be perfectly synchronized. Do not use timestamps alone to establish message order.
