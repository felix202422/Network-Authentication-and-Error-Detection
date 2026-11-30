# 12. Timestamps and acknowledgements

Both applications stamp their log lines, and every application message carries two additional
timestamps: one from the sender and one from the receiver.

## Timestamps used in this project

| Timestamp | Where it appears | Set by |
|---|---|---|
| Log timestamp | Prefix of every client and server log line | The application writing the log |
| Sender timestamp | `payload.sender_timestamp`, logged by both applications | Client, when it builds the message |
| Receiver timestamp | Logged by the server and returned in the acknowledgement | Server, when it processes the message |

All four use UTC with millisecond precision in ISO 8601 form, for example:

```text
2026-11-30T14:05:25.074+00:00
```

`+00:00` means UTC. The `T` separates date and time.

## The acknowledgement frame

After every message the server sends one acknowledgement line of JSON:

```json
{
  "type": "ack",
  "sequence": 1,
  "sequence_valid": true,
  "crc_valid": true,
  "receiver_timestamp": "2026-11-30T14:05:25.074+00:00"
}
```

Field by field:

| Field | Meaning |
|---|---|
| `type` | Identifies the frame as an acknowledgement |
| `sequence` | The sequence number the server just processed |
| `sequence_valid` | Whether that number matched the server's expectation |
| `crc_valid` | Whether the recomputed CRC32 matched the received one |
| `receiver_timestamp` | The server's UTC time when it processed the message |

The client displays each of these as separate log lines, for example:

```text
[<timestamp>] Server acknowledgement for sequence 1
[<timestamp>] Sequence verification: PASS
[<timestamp>] CRC verification: PASS
[<timestamp>] Receiver timestamp: 2026-11-30T14:05:25.074+00:00
```

## Why timestamps are useful — and their limits

Timestamps let you see the delay between sending and receiving, and help correlate the client and
server logs from one test run.

They are **not** a reliable ordering mechanism:

- the two VMs' clocks may not be synchronised, so the receiver time can appear *earlier* than the
  sender time;
- small clock adjustments can move timestamps backwards;
- a timestamp does not prove that a message arrived or was accepted.

Use the **sequence number** to reason about order, the **CRC32 result** to reason about payload
integrity, and the **acknowledgement** to know the server actually replied. Think of timestamps as
context, not proof.

> If you need trustworthy ordering across machines, synchronise clocks with NTP first — but still
> use sequence numbers rather than timestamps for protocol correctness.

## Troubleshooting

| Symptom | Explanation / fix |
|---|---|
| Receiver time is earlier than sender time | Clock skew between VMs; expected when NTP is not configured |
| No acknowledgement appears | The server may have closed the connection after an error — check its log |
| Client shows `ConnectionError: Server disconnected` | The server stopped or the connection dropped; restart both applications for a clean session |

Next: [13 — Testing and results](13-testing-and-results.md).
