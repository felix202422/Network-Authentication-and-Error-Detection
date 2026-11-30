# 13. Testing and results

## Test checklist

| Test | Action | Expected result |
|---|---|---|
| Network | Ping Ubuntu from `clientA` | Replies received |
| Authentication success | Enter valid lab credentials | Authenticated |
| Authentication rejection | Enter incorrect password | Rejected |
| Message transfer | Send ordinary text | Server logs message |
| Sequence | Send multiple messages | Sequence increments and validates |
| CRC normal | Send with corruption disabled | CRC PASS |
| CRC corruption | Enable corruption and send | CRC FAIL |
| Timestamps | Send a message | Sender and receiver UTC times appear |
| Acknowledgement | Send a message | Client displays server ACK |

## Observed in the completed lab session

- Server received a connection from `192.168.56.10`.
- Authentication succeeded for the lab account.
- Sequence values 1 and 2 were accepted.
- Normal messages produced CRC PASS.
- The deliberate corruption test on sequence 3 produced CRC FAIL, as intended.
- Client received server acknowledgements.

These are results reported from the completed lab session. Add screenshots captured from your own VMs to the matching `screenshots/` directories. Do not fabricate evidence.
