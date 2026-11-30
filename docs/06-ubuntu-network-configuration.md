# 6. Ubuntu network configuration

Ubuntu needs three things: an address on the server segment, a route back to the client segment,
and no accidental conflicts with its NAT interface.

> **Before you start:** all commands in this document run **on the Ubuntu VM**. In the tested lab
> the lab interface was `enp0s8`; confirm your own name first.

## Step 1 — Identify the lab interface

```bash
ip -br addr
ip route
```

Expected: two (or more) interfaces. In the tested lab:

| Interface | Address | Purpose |
|---|---|---|
| `enp0s3` | `10.0.2.15/24` | NAT adapter — internet access only, not used by the lab |
| `enp0s8` | `192.168.57.10/24` | Lab adapter — the address the client connects to |

If your lab interface has no address yet, assign one:

```bash
sudo ip addr add 192.168.57.10/24 dev enp0s8
sudo ip link set enp0s8 up
```

> Many installations get this address from the VirtualBox network automatically (DHCP). Check with
> `ip -br addr` before adding it manually, so you do not assign it twice.

## Step 2 — Check the route to the router

```bash
ip route get 192.168.57.1
```

Expected: output containing `via 192.168.57.1` and your lab interface name. This is normally
created automatically with the address.

## Step 3 — Add the return route to the client segment

The server segment knows `192.168.57.0/24` directly, but it has no idea how to reach
`192.168.56.0/24` — that network only exists behind Kali. Add the route:

```bash
sudo ip route add 192.168.56.0/24 via 192.168.57.1 dev enp0s8
```

Line by line:

1. `192.168.56.0/24` — the destination network (the client segment).
2. `via 192.168.57.1` — send it to Kali's router address.
3. `dev enp0s8` — leave through the lab interface.

If the route may already exist, inspect first to avoid a duplicate-route error:

```bash
ip route
ip route get 192.168.56.10
```

Expected for the second command: `192.168.56.10 via 192.168.57.1 dev enp0s8`.

## Step 4 — Verify

```bash
ping -c 4 192.168.57.1     # Ubuntu -> Kali router
ping -c 4 192.168.56.10    # Ubuntu -> client namespace (Kali forwarding must be on)
```

Expected output for each: four replies ending with `0% packet loss`.

If the first ping fails, check the shared lab network (both adapters attached, both addresses
present). If the first works but the second fails, go back to
[05 — Kali router configuration](05-kali-router-configuration.md) and check forwarding and the
firewall rules.

## Step 5 — Confirm the server port is free

```bash
ss -lntp | grep ':5000' || echo "port 5000 free"
```

Expected: `port 5000 free`, or a line showing your own server process once it is running. If
another process owns the port, either stop it or start the server with a different port:
`export APP_PORT=5001` (and point the client at the same port).

## Persistence note

`ip route add` and `ip addr add` are **temporary** and reset on reboot. Once the configuration is
verified, make it permanent with the network manager of your Ubuntu release (Netplan on modern
Ubuntu, or `systemd-networkd`). Only do this after a full successful test run, and keep the same
addresses.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `RTNETLINK answers: File exists` | The route or address already exists | Run `ip route` / `ip -br addr` and skip the step if it is present |
| Ubuntu cannot ping the client namespace | Missing return route, or Kali forwarding/firewall off | Re-check Step 3 and document 05 Steps 6–7 |
| Client connects but gets no reply | Server not running | Start it: see [08 — Application setup and run](08-application-setup-and-run.md) |
| `bind: Address already in use` when starting the server | Another process holds port 5000 | See Step 5 |

Next: [07 — Network connectivity testing](07-network-testing.md).
