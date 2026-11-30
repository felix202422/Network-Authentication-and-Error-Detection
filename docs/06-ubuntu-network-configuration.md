# 6. Ubuntu network configuration

Identify the lab-facing interface:

```bash
ip -br addr
ip route
```

In the completed lab, Ubuntu used `enp0s8` with `192.168.57.10/24`. Its return route to the client subnet was:

```bash
sudo ip route add 192.168.56.0/24 via 192.168.57.1 dev enp0s8
```

If the route may already exist, inspect first:

```bash
ip route
ip route get 192.168.56.10
```

The lookup should use gateway `192.168.57.1` through `enp0s8`.

Verify:

```bash
ping -c 4 192.168.57.1
ping -c 4 192.168.56.10
```

The commands above create a temporary route. Configure persistence using the network manager appropriate to your Ubuntu release only after the temporary configuration is verified.
