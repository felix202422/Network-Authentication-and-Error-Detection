# 5. Kali router configuration

## Inspect first

```bash
ip -br addr
ip route
sudo iptables -L FORWARD -n -v --line-numbers
sudo ip netns list
```

The tested interface names were `veth-host` (client side) and `vboxnet1` (Ubuntu side). Confirm your actual names before using any interface-specific command.

## Enable IPv4 forwarding

```bash
sudo sysctl -w net.ipv4.ip_forward=1
sysctl net.ipv4.ip_forward
```

The reported value should be `1`.

## Namespace and firewall

The completed lab used a namespace called `clientA`, with address `192.168.56.10/24` and gateway `192.168.56.254`. The Kali host-side veth address was `192.168.56.254/24`.

Forwarding must be allowed between the two lab interfaces in both directions. Inspect existing rules and add only the narrowly scoped rules required for this lab. Do not flush the firewall or change the default policy to ACCEPT.

## Verify

```bash
sudo ip netns exec clientA ping -c 4 192.168.56.254
sudo ip netns exec clientA ping -c 4 192.168.57.10
```
