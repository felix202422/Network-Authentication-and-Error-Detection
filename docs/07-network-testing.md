# 7. Network connectivity testing

Run these checks **before** starting any application. They prove that packets can cross both
segments in both directions, which is a prerequisite for everything else.

## Part A — State of the Kali machine

Run on **Kali**:

```bash
ip -br addr
ip route
sysctl net.ipv4.ip_forward
sudo iptables -L FORWARD -n -v --line-numbers
sudo ip netns list
sudo ip netns exec clientA ip -br addr
sudo ip netns exec clientA ip route
```

**Expected results:**

| Command | What to look for |
|---|---|
| `ip -br addr` | The lab interface with `192.168.57.1`, and `veth-host` with `192.168.56.254`, both `UP` |
| `sysctl net.ipv4.ip_forward` | `net.ipv4.ip_forward = 1` |
| `iptables … FORWARD` | Two ACCEPT rules for `192.168.56.0/24` ↔ `192.168.57.0/24`, with rising packet counters |
| `ip netns list` | `clientA` |
| `ip netns exec clientA ip -br addr` | `192.168.56.10` on the namespace interface, `UP` |
| `ip netns exec clientA ip route` | `default via 192.168.56.254` |

The packet counters on the FORWARD rules are a quick health signal: if they stay at `0` while you
ping, the rules are not matching (wrong interface or address).

## Part B — Pings from the client namespace

Run on **Kali**:

```bash
sudo ip netns exec clientA ping -c 4 192.168.56.254    # 1. client -> its gateway
sudo ip netns exec clientA ping -c 4 192.168.57.10     # 2. client -> Ubuntu server
```

**Expected results:**

1. Four replies from `192.168.56.254`, `0% packet loss` — proves the virtual cable and addresses.
2. Four replies from `192.168.57.10`, `0% packet loss` — proves the whole path through the router.

If (1) works but (2) does not, the fault is in forwarding, the firewall, or Ubuntu's configuration
— see Part C.

## Part C — State and pings on the server machine

Run on **Ubuntu**:

```bash
ip -br addr
ip route
ip route get 192.168.56.10
ping -c 4 192.168.57.1     # Ubuntu -> Kali router
ping -c 4 192.168.56.10    # Ubuntu -> client namespace
```

**Expected results:**

| Command | What to look for |
|---|---|
| `ip -br addr` | Lab interface with `192.168.57.10`, `UP` |
| `ip route get 192.168.56.10` | `via 192.168.57.1` through the lab interface |
| `ping 192.168.57.1` | `0% packet loss` |
| `ping 192.168.56.10` | `0% packet loss` |

## Part D — Is the path ready for the application?

| Check | Command | Ready when |
|---|---|---|
| Forwarding path works | Part B, ping 2 | Replies arrive |
| Return path works | Part C, ping 2 | Replies arrive |
| Server port reachable | On Kali: `sudo ip netns exec clientA bash -c 'timeout 3 bash -c "</dev/tcp/192.168.57.10/5000" && echo open || echo closed'` | `open` (start the server first, see [08](08-application-setup-and-run.md)) |

## If a ping fails

Work through this list in order — each step assumes the previous one passed:

1. **Client cannot reach its gateway (Part B, 1):** namespace address, veth pair, interfaces up
   ([05](05-kali-router-configuration.md) Steps 3–5).
2. **Gateway reachable but Ubuntu is not (Part B, 2):** IPv4 forwarding, FORWARD rules, and
   Ubuntu's address ([05](05-kali-router-configuration.md) Steps 6–7).
3. **Ubuntu cannot ping back:** the return route on Ubuntu
   ([06](06-ubuntu-network-configuration.md) Step 3) and the reverse-direction firewall rule.
4. **Ping works but TCP does not:** the server process is not running or listens on another port —
   check `ss -lntp | grep ':5000'` on Ubuntu.

For anything else, see [14 — Troubleshooting](14-troubleshooting.md).

Next: [08 — Application setup and run](08-application-setup-and-run.md).
