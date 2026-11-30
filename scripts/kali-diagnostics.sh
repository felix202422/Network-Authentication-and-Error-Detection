#!/usr/bin/env bash
set -u
echo '=== Interfaces ==='
ip -br addr
echo '=== Routes ==='
ip route
echo '=== IPv4 forwarding ==='
sysctl net.ipv4.ip_forward
echo '=== FORWARD firewall rules ==='
sudo iptables -L FORWARD -n -v --line-numbers
echo '=== Namespaces ==='
sudo ip netns list
echo '=== clientA addresses and routes ==='
sudo ip netns exec clientA ip -br addr
sudo ip netns exec clientA ip route
