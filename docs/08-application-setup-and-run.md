# 8. Application setup and run

## Python/Tkinter
On both VMs:

```bash
python3 --version
python3 -m tkinter
```

Install the OS Tkinter package if the test window does not open.

## Server on Ubuntu

From the repository root, configure a disposable lab account and start the server:

```bash
export APP_USERNAME='student'
export APP_PASSWORD='choose-a-new-lab-only-password'
python3 src/server/server.py
```

The server listens on `0.0.0.0` and TCP port `5000` by default. `APP_PORT` can override the port.

## Client on Kali

The GUI must run inside the `clientA` namespace so that the connection originates from `192.168.56.10`. Launch from the active graphical desktop session, passing the correct display authorization values:

```bash
sudo ip netns exec clientA env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" python3 src/client/client.py
```

If `DISPLAY` or `XAUTHORITY` is not passed into the elevated command, inspect their values in the logged-in desktop session. Avoid disabling X access control globally.

Enter the same username/password in the client window. The server address defaults to `192.168.57.10` and port `5000`.
