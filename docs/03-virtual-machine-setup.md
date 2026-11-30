# 3. Virtual machine setup

1. Create a Kali Linux VM and an Ubuntu VM in VirtualBox.
2. Install both operating systems and verify they boot.
3. Configure Kali with its normal internet-facing adapter and the lab-facing adapters needed for the client and router-side networks.
4. Configure Ubuntu with its internet-facing adapter and a lab adapter connected to the same virtual network as Kali's router-side lab interface.
5. Keep the client subnet distinct from the Ubuntu server subnet; Kali routes between them.
6. Boot both guests and inspect their actual interfaces:

```bash
ip -br addr
ip route
```

Record which guest interface maps to each VirtualBox adapter. Adapter numbering and interface names are environment-specific. Do not proceed until you have positively identified the lab interfaces.
