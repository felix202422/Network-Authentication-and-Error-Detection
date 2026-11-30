# 14. Troubleshooting

Work from the bottom of the network stack upwards: first prove connectivity, then authentication,
then message handling. Each row assumes the earlier checks passed.

## Network problems

| Symptom | Likely cause | What to do |
|---|---|---|
| Client cannot ping its gateway (`192.168.56.254`) | Namespace interface has no address or is down | On Kali: `sudo ip netns exec clientA ip -br addr`; re-run [05](05-kali-router-configuration.md) Steps 3–5 |
| Gateway ping works, Ubuntu (`192.168.57.10`) does not | IPv4 forwarding off, or FORWARD rules missing | `sysctl net.ipv4.ip_forward` must show `1`; inspect `sudo iptables -L FORWARD -n -v` for both lab ranges |
| Ubuntu cannot ping the client (`192.168.56.10`) | Missing return route | On Ubuntu: `ip route get 192.168.56.10` must show `via 192.168.57.1`; re-run [06](06-ubuntu-network-configuration.md) Step 3 |
| FORWARD rule counters stay at zero | Rules don't match the actual addresses, or traffic never reaches Kali | Re-check both addresses and that both VMs share the same lab network |
| Ping works but TCP connection times out | No listener, or firewall blocking the port | On Ubuntu: `ss -lntp \| grep ':5000'`; start the server; ensure only the narrow FORWARD rules were added |
| `bind: Address already in use` | Another process holds port 5000 | Find it with `sudo ss -lntp \| grep ':5000'`; stop it, or set `APP_PORT` to a free port on both sides |

## Connection and authentication problems

| Symptom | Likely cause | What to do |
|---|---|---|
| `Connection refused` | Host reachable, no server listening | Start the server window on Ubuntu and confirm the Status is green |
| `Name or service not known` | Invalid Server IP text in the client form | Enter exactly `192.168.57.10` (or your lab's server address) — no extra characters |
| `Authentication rejected` | Username or password differs from the server's environment variables | Recheck `APP_USERNAME` / `APP_PASSWORD` in the server terminal; `export` applies only to that terminal |
| Server logs `Authentication failed.` | Wrong password, wrong username, or mismatched PBKDF2 settings | Both binaries use 200 000 iterations — confirm the files are unmodified and use the same password |
| `Connection error: Server disconnected` | Server closed the socket, often after a failed authentication | Check the server log, then reconnect with correct credentials |
| Connection hangs after clicking Connect | Routing broken; TCP handshake incomplete | Return to [07 — Network connectivity testing](07-network-testing.md) |

The client re-enables its **Authenticate and Connect** button after any failure, so you can retry
without restarting the application.

## GUI problems

| Symptom | Likely cause | What to do |
|---|---|---|
| Client window will not open inside the namespace | `DISPLAY` / `XAUTHORITY` were not passed into `ip netns exec` | Inspect their values in your desktop terminal with `echo "$DISPLAY"` / `echo "$XAUTHORITY"`, then use the full command from [08](08-application-setup-and-run.md) Step 4 |
| Client window opens but shows `Status: Disconnected` | Normal before connecting | Enter credentials and click *Authenticate and Connect* |
| Tkinter test window fails | Package missing | `sudo apt install -y python3-tk`, then `python3 -m tkinter` |
| Server GUI shows `Status: Starting...` forever | The listener thread failed (for example port in use) | Check the log inside the window and the `ss` command above |

Never fix display problems with `xhost +`: it removes access control for every user on the machine.
Pass the display variables to the namespace process instead.

## Message-handling problems

| Symptom | Likely cause | What to do |
|---|---|---|
| CRC FAIL with corruption box unticked | Payload changed between checksumming and receipt, or code differs | Compare both `calculate_crc` functions — both must use `sort_keys=True` and `separators=(",", ":")` |
| CRC FAIL with corruption box ticked | Expected behaviour | The client appends `[CORRUPTED]` *after* computing the checksum; see [11](11-crc32-error-detection.md) |
| `Sequence valid: False` | Application state out of sync | Restart **both** applications so both counters start at 1; GUI sends only correct numbers, so an unexpected number comes from a custom/scripted client |
| No acknowledgement | Connection dropped, or frame type not `message` | Inspect server log; restart both applications for a clean session |
| Receiver time is earlier than sender time | VM clocks not synchronised | Expected without NTP; use sequence numbers for ordering, not timestamps |

## Collecting diagnostics

The repository provides one helper script per machine. Run them and include their output in a bug
report (remove anything sensitive first):

```bash
# On Kali
bash scripts/kali-diagnostics.sh

# On Ubuntu
bash scripts/ubuntu-diagnostics.sh
```

## Still stuck?

1. Re-run [07 — Network connectivity testing](07-network-testing.md) from Part A.
2. Restart both applications to reset in-memory state.
3. Open a GitHub issue with the exact commands, log excerpts, VM versions and diagnostic output.
   Never include real passwords. For security concerns, see [SECURITY.md](../SECURITY.md).
