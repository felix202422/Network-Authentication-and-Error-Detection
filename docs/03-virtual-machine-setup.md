# 3. Virtual machine setup

This guide creates the two virtual machines and wires them together. Work through it in order.

## What the finished environment looks like

| VM | Adapters | Networks |
|---|---|---|
| **Kali Linux** | Adapter 1: NAT (internet access for updates) | `10.0.2.0/24` (VirtualBox default) |
| | Adapter 2: lab adapter shared with Ubuntu | the `192.168.57.0/24` server segment |
| **Ubuntu** | Adapter 1: NAT (internet access for updates) | `10.0.2.0/24` |
| | Adapter 2: lab adapter shared with Kali | the `192.168.57.0/24` server segment |

The **client segment** (`192.168.56.0/24`) does not exist in VirtualBox at all: it is created later
*inside* Kali with a virtual cable (veth pair) and a network namespace
([document 05](05-kali-router-configuration.md)).

## Procedure

1. **Create the Kali Linux VM.**
   In VirtualBox choose *New*, name it (for example `kali-lab`), select *Linux → Debian (64-bit)*
   or the Kali image provided by OffSec, and attach the Kali ISO.

2. **Create the Ubuntu VM.**
   Choose *New*, name it (for example `ubuntu-server`), select *Linux → Ubuntu (64-bit)*, and
   attach the Ubuntu ISO.

3. **Install both operating systems.**
   Follow each installer's defaults. Create users you can log in to; you will need `sudo`.

4. **Add the internet-facing adapter to both VMs.**
   *Settings → Network → Adapter 1 → Attached to: NAT*. This is only for `apt` updates; the lab
   does not use it.

5. **Create the shared lab network.**
   Both VMs must share one network segment in the `192.168.57.0/24` range. Two VirtualBox options
   work:

   - *Internal Network* (recommended for this lab): create it once with any name (for example
     `labnet`) and attach **Adapter 2 of both VMs** to it. No host traffic is involved, which keeps
     the lab isolated.
   - *Host-only Network*: also works, but make sure the host's address for that network does not
     collide with `192.168.57.1`, which Kali uses as its router address in this project.

   > Note: the exact VirtualBox network type used in the original session was not recorded. What
   > matters is that both VMs can reach each other in `192.168.57.0/24`, with Kali holding
   > `192.168.57.1` and Ubuntu holding `192.168.57.10`.

6. **Boot both guests and inspect their interfaces:**

   ```bash
   ip -br addr
   ip route
   ```

7. **Record which guest interface maps to which VirtualBox adapter.**
   In the tested lab Ubuntu used `enp0s8` for the lab adapter (`192.168.57.10`) and `enp0s3` for
   NAT (`10.0.2.15`); Kali's router-side lab interface was recorded as `vboxnet1`
   (`192.168.57.1`). Your names may differ — `enp0s8`, `enp1s0`, `eth1` and similar are all
   plausible.

8. **Do not proceed until you have positively identified the lab interface on each machine.**
   Every later command that names an interface must use *your* names.

## Verification checklist

- [ ] Both VMs boot to a login prompt.
- [ ] Both have internet access through Adapter 1 (try `ping -c 3 1.1.1.1`).
- [ ] Kali and Ubuntu can ping each other's lab address:
      on Kali `ping -c 3 192.168.57.10`, on Ubuntu `ping -c 3 192.168.57.1`.
- [ ] You have written down the lab interface name on each machine.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| VMs cannot ping each other | Adapter 2 is not attached to the same network type on both VMs — re-check step 5 |
| No second adapter visible in the guest | Shut the VM down, add the adapter in *Settings → Network*, then boot |
| Address already assigned by another service | Choose a different unused range in `192.168.57.0/24` and update every document consistently |

Next: [04 — Network topology and addressing](04-network-topology.md).
