# 10. Sequence numbers

The client starts at sequence number 1 and increments the number for each message. The server begins by expecting sequence 1, checks the received number, and increments its expected value.

Expected normal session:

| Message | Sequence | Expected status |
|---|---:|---|
| First | 1 | PASS |
| Second | 2 | PASS |
| Third | 3 | PASS |

TCP already provides an ordered byte stream within a connection. The explicit sequence field demonstrates application-level tracking and helps identify unexpected application message order or state.
