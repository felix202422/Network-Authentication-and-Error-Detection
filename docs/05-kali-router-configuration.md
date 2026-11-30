# 5. Kali router configuration

Kali performs three jobs in this lab: it hosts the **client namespace**, carries the **client
segment**, and **forwards** packets to the server segment under firewall control.

> **Before you start:** all commands in this document run **on the Kali VM**. Interface names used
> below (`veth-host`, `veth-client`, `vboxnet1`) match the tested lab — substitute your own names
> after checking them. The original session's exact commands were not recorded; the procedure
> below rebuilds the same documented layout.

## Step 1 — Inspect first

Never configure an interface you have not identified:

```bash
ip -br addr                       # interfaces and addresses
ip route                          # routing table
sudo iptables -L FORWARD -n -v --line-numbers   # current forwarding rules
sudo ip netns list                # existing namespaces (may be empty)
```

Write down:

- which interface has `192.168.57.1` (the lab interface toward Ubuntu),
- whether `clientA` already exists.

## Step 2 — Create the client namespace

A **namespace** is a private network stack: its own interfaces, addresses and routes, isolated from
the rest of the machine.

```bash
sudo ip netns add clientA
sudo ip netns list
```

Expected output: one line, `clientA`.

## Step 3 — Create the virtual cable (veth pair)

A veth pair behaves like a cable with two ends: packets entering one end leave the other.

```bash
sudo ip link add veth-host type veth peer name veth-client
sudo ip link set veth-client netns clientA
```

Line by line:

1. `ip link add … type veth` — creates the two paired interfaces.
2. `ip link set veth-client netns clientA` — moves one end into the namespace. The other end
   (`veth-host`) stays on the Kali host.

## Step 4 — Address both ends

On the Kali host:

```bash
sudo ip addr add 192.168.56.254/24 dev veth-host
sudo ip link set veth-host up
```

Inside the namespace:

```bash
sudo ip netns exec clientA ip addr add 192.168.56.10/24 dev veth-client
sudo ip netns exec clientA ip link set lo up
sudo ip netns exec clientA ip link set veth-client up
```

- `192.168.56.254` is the gateway address on segment 1.
- `192.168.56.10` is the client's own address.
- `lo` (loopback) must be brought up inside the namespace or many local services misbehave.

## Step 5 — Set the client's default route

```bash
sudo ip netns exec clientA ip route add default via 192.168.56.254
```

Everything the client sends that is not on its local segment goes to `192.168.56.254` — that is
how packets reach the router.

Verify:

```bash
sudo ip netns exec clientA ip route
```

Expected: a line `default via 192.168.56.254 dev veth-client`.

## Step 6 — Enable IPv4 forwarding

```bash
sudo sysctl -w net.ipv4.ip_forward=1
sysctl net.ipv4.ip_forward
```

Expected output of the second command: `net.ipv4.ip_forward = 1`. Without this, the machine drops
packets arriving on one interface that must leave through another.

> This setting is temporary and resets on reboot. Re-run it, or set it permanently in
> `/etc/sysctl.conf`, after you have verified the lab works.

## Step 7 — Open the firewall for this lab only

Forwarding must be allowed between the two lab segments **in both directions**. Inspect existing
rules first, then add only these narrowly scoped rules:

```bash
sudo iptables -L FORWARD -n -v --line-numbers

sudo iptables -A FORWARD -s 192.168.56.0/24 -d 192.168.57.0/24 -j ACCEPT
sudo iptables -A FORWARD -s 192.168.57.0/24 -d 192.168.56.0/24 -j ACCEPT
```

What each rule does:

| Rule | Meaning |
|---|---|
| `-A FORWARD -s 192.168.56.0/24 -d 192.168.57.0/24` | Allow client-segment traffic heading to the server segment |
| `-A FORWARD -s 192.168.57.0/24 -d 192.168.56.0/24` | Allow the server segment's replies coming back |

Both rules match only the two lab ranges, so the rest of the firewall keeps its previous behaviour.

**Do not** flush the firewall or change the default policy to `ACCEPT` — that would expose the
machine far beyond this lab.

## Step 8 — Verify the Kali side

```bash
sudo ip netns exec clientA ping -c 4 192.168.56.254    # client -> gateway
sudo ip netns exec clientA ping -c 4 192.168.57.10     # client -> Ubuntu (requires doc 06)
```

Expected output for each: four lines of `64 bytes from …`, ending with packet-loss statistics of
`0% packet loss`.

If the first ping fails, check Steps 3–5 (cable, addresses, up state). If the first succeeds but
the second fails, check Steps 6–7 (forwarding, firewall) and then
[06 — Ubuntu network configuration](06-ubuntu-network-configuration.md).

## Persistence note

Almost everything in this document is **temporary** and disappears on reboot: the namespace, veth
pair, addresses, routes, `sysctl` setting and iptables rules. After a reboot, repeat Steps 2–7
(unless you have explicitly saved the iptables rules). Only configure permanent storage once the
temporary setup is verified.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `RTNETLINK answers: File exists` | Namespace or link already created | Check with `sudo ip netns list` and `ip link show` before re-running |
| Ping to gateway works, ping to Ubuntu fails | Forwarding off or firewall too tight | Confirm `net.ipv4.ip_forward = 1` and re-check the two FORWARD rules |
| `connect: Network is unreachable` from the client app | Default route missing in the namespace | Re-run Step 5 |
| Ping works, TCP connection times out | Server not running or wrong server address | Start the server ([08](08-application-setup-and-run.md)) and confirm the client points at `192.168.57.10` |

Next: [06 — Ubuntu network configuration](06-ubuntu-network-configuration.md).
