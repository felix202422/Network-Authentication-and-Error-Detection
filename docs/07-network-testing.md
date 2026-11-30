# 7. Network connectivity testing

Run on Kali:

```bash
ip -br addr
ip route
sysctl net.ipv4.ip_forward
sudo iptables -L FORWARD -n -v --line-numbers
sudo ip netns exec clientA ip -br addr
sudo ip netns exec clientA ip route
```

Run from the client namespace:

```bash
sudo ip netns exec clientA ping -c 4 192.168.56.254
sudo ip netns exec clientA ping -c 4 192.168.57.10
```

Run on Ubuntu:

```bash
ip -br addr
ip route
ip route get 192.168.56.10
ping -c 4 192.168.57.1
ping -c 4 192.168.56.10
```

Expected results: client gateway and Ubuntu respond; Ubuntu's route to `192.168.56.10` uses `192.168.57.1` via its lab interface.

If client-to-server ping fails, check Kali forwarding/firewall and Ubuntu addressing. If Ubuntu cannot ping the client, inspect its return route and reverse forwarding rules. If ping works but TCP does not, check the server process and port 5000.
