# 4. Network topology and addressing

## Address plan used in the completed lab

| Node / interface | Address | Role |
|---|---|---|
| Kali namespace `clientA` | `192.168.56.10/24` | Where the client application runs and originates its connection |
| Kali `veth-host` | `192.168.56.254/24` | Default gateway for `clientA`; the client's door into the router |
| Kali `vboxnet1` | `192.168.57.1/24` | Router interface facing the Ubuntu server segment |
| Ubuntu `enp0s8` | `192.168.57.10/24` | Server-side lab interface; the address the client connects to |
| Ubuntu `enp0s3` | `10.0.2.15/24` | NAT-facing interface in the tested setup (internet only, unused by the lab) |
| Application TCP port | `5000` | Port the server listens on (`0.0.0.0:5000`) |

Interface names are environment-specific. Confirm yours with `ip -br addr` before using any
interface-specific command.

## Two segments, one router

```text
   SEGMENT 1                    KALI MACHINE                   SEGMENT 2
192.168.56.0/24                                       192.168.57.0/24

 clientA                        IPv4 forwarding          vboxnet1           Ubuntu enp0s8
192.168.56.10  <== veth ==>  192.168.56.254  ==>  (router)  ==>  192.168.57.1  <==  192.168.57.10
   (client)                     (client gateway)        (firewall)        (server segment)      (server)
                                                                                            TCP :5000
```

- **Segment 1** (`192.168.56.0/24`) carries traffic between the client namespace and Kali's
  `veth-host` interface. It is a virtual cable created inside Kali.
- **Segment 2** (`192.168.57.0/24`) is the VirtualBox network shared between Kali and Ubuntu.
- **Kali** joins the two segments by forwarding packets between them, constrained by narrowly
  scoped firewall rules.

## Logical path of one message

```text
clientA 192.168.56.10/24
  -> Kali veth-host 192.168.56.254/24      (default route for the namespace)
  -> Kali router                           (IPv4 forwarding + iptables FORWARD rules)
  -> Kali vboxnet1 192.168.57.1/24
  -> Ubuntu enp0s8 192.168.57.10/24
  -> TCP server port 5000
```

## Return traffic

Replies follow the mirror image of that path, which is why Ubuntu needs an explicit route back to
the client segment:

```text
192.168.56.0/24 via 192.168.57.1 dev enp0s8
```

Without this route the server can receive a connection but never answer it.

## Mermaid view

```mermaid
flowchart LR
    subgraph SEG1["Segment 1: 192.168.56.0/24"]
        CLIENT["clientA namespace<br/>192.168.56.10"]
        GW["Kali veth-host<br/>192.168.56.254"]
    end
    subgraph KALI["Kali Linux router"]
        FWD["IPv4 forwarding<br/>iptables FORWARD rules"]
        RTR["Kali lab interface<br/>192.168.57.1"]
    end
    subgraph SEG2["Segment 2: 192.168.57.0/24"]
        SRV["Ubuntu enp0s8<br/>192.168.57.10<br/>TCP port 5000"]
    end
    CLIENT --- GW
    GW --- FWD
    FWD --- RTR
    RTR <--> SRV
```

## Rules of thumb

- Do not change unrelated Wi-Fi, Docker or host interfaces while configuring this lab.
- Keep both lab segments private; the VMs' NAT adapters handle internet access separately.
- If you change any address here, change it everywhere: this document, the client's default server
  address, and the commands in documents 05, 06 and 07.

Next: [05 — Kali router configuration](05-kali-router-configuration.md).
