# 2. System requirements

- Host computer capable of running two Linux VMs.
- VirtualBox or equivalent hypervisor.
- Kali Linux VM and Ubuntu VM.
- Python 3 and Tkinter on both VMs.
- Two isolated lab subnets, with Kali acting as the router between them.

Check Python on both systems:

```bash
python3 --version
```

Check Tkinter:

```bash
python3 -m tkinter
```

If Tkinter is missing on Debian/Ubuntu-based systems, install the OS package `python3-tk`.

Identify interfaces before changing addresses:

```bash
ip -br link
ip -br addr
ip route
```

Interface names vary by VM and hypervisor. Do not assume the example names match another installation.
