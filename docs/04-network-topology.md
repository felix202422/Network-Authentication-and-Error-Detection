# 4. Network topology and addressing

## Address plan used in the completed lab

| Node/interface | Address | Role |
|---|---|---|
| Kali namespace `clientA` | `192.168.56.10/24` | Client |
| Kali `veth-host` | `192.168.56.254/24` | Client gateway |
| Kali `vboxnet1` | `192.168.57.1/24` | Router interface toward Ubuntu |
| Ubuntu `enp0s8` | `192.168.57.10/24` | Server-side interface |
| Ubuntu `enp0s3` | `10.0.2.15/24` | NAT interface in tested setup |

Ubuntu return route:

```text
192.168.56.0/24 via 192.168.57.1 dev enp0s8
```

## Logical path

```text
clientA 192.168.56.10/24
  -> Kali veth-host 192.168.56.254/24
  -> Kali router (IPv4 forwarding)
  -> Kali vboxnet1 192.168.57.1/24
  -> Ubuntu enp0s8 192.168.57.10/24
  -> TCP server port 5000
```

Do not change unrelated Wi-Fi, Docker, or host interfaces while configuring this lab.
