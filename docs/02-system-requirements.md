# 2. System requirements

## What you need

| Requirement | Details |
|---|---|
| Host computer | Enough CPU and RAM to run **two** Linux virtual machines at the same time (8 GB RAM or more recommended) |
| Hypervisor | [VirtualBox](https://www.virtualbox.org/) or any equivalent product |
| Guest operating systems | One **Kali Linux** VM (client + router) and one **Ubuntu** VM (server) |
| Python 3 | Any Python 3.x on both VMs |
| Tkinter | Python's GUI toolkit, installed as the OS package `python3-tk` on Debian-based systems |
| Git | To clone the repository on both VMs |
| Network | Two isolated lab segments, with Kali routing between them |

There are **no third-party Python packages**. `requirements.txt` documents that the project uses
only the Python standard library; Tkinter ships with the OS package `python3-tk`.

## Step 1 — Check Python on both VMs

Run this on Kali **and** on Ubuntu:

```bash
python3 --version
```

Expected output: any version line, for example `Python 3.11.2`. The project works with any
Python 3 release.

## Step 2 — Check Tkinter on both VMs

```bash
python3 -m tkinter
```

Expected result: a small window titled `tk` opens. Close it to continue.

If the command fails with `ModuleNotFoundError: No module named 'tkinter'`, install the package:

```bash
sudo apt update
sudo apt install -y python3-tk
```

Run `python3 -m tkinter` again to confirm the fix.

## Step 3 — Identify your interfaces before changing anything

Run on both VMs:

```bash
ip -br link     # list network interfaces and their state
ip -br addr     # list interfaces with their addresses
ip route        # show the routing table
```

Write down which interface has which address. **Interface names vary by VM and hypervisor** — the
names used in this project's tested lab (`veth-host`, `vboxnet1`, `enp0s8`, `enp0s3`) are examples,
not guarantees for your installation. Do not continue until you can positively identify the lab
interface on each machine.

## Troubleshooting

| Symptom | What to check |
|---|---|
| `python3: command not found` | Install it: `sudo apt install -y python3` |
| Tkinter test window does not open | Install `python3-tk` (see Step 2), then retry |
| `ip` reports `Operation not permitted` | Some commands need `sudo` |
| Interfaces do not match the documentation names | Normal — substitute your own names in every command |

Next: [03 — Virtual machine setup](03-virtual-machine-setup.md).
