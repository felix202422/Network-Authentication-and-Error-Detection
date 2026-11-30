# 8. Application setup and run

Once [document 07](07-network-testing.md) passes, start the two applications. The **server runs on
Ubuntu**, the **client runs on Kali inside the `clientA` namespace**.

## Step 1 — Check Python and Tkinter (both machines)

```bash
python3 --version
python3 -m tkinter
```

Expected: a version line, and a small test window that you can close. If the window does not
appear, install it with `sudo apt install -y python3-tk` ([02 — System requirements](02-system-requirements.md)).

## Step 2 — Get the code (both machines)

```bash
git clone https://github.com/felix202422/Network-Authentication-and-Error-Detection.git
cd Network-Authentication-and-Error-Detection
```

There is nothing to `pip install` — the project uses only the Python standard library.

## Step 3 — Start the server (Ubuntu)

From the repository root on Ubuntu:

```bash
export APP_USERNAME='student'
export APP_PASSWORD='choose-a-new-lab-only-password'
python3 src/server/server.py
```

What this does:

| Command | Purpose |
|---|---|
| `export APP_USERNAME=…` | The username the client must present. Use `student` to match the client's default. |
| `export APP_PASSWORD=…` | The lab-only password. Invent a new one; never reuse or commit a real password. |
| `python3 src/server/server.py` | Launches the server GUI. |

Notes:

- The server **refuses to start** without both variables and prints a clear error if they are
  missing.
- `export` lasts only for the current terminal window. Set the variables again in any new terminal
  before starting the server.
- The optional `APP_PORT` variable changes the port (default `5000`).

**Expected output in the server window:**

```text
Status: Listening on TCP port 5000          (green)
[<timestamp>] Server listening on 0.0.0.0:5000
```

Leave this window open.

## Step 4 — Start the client (Kali)

Run from the repository root in a **terminal on the Kali desktop**:

```bash
sudo ip netns exec clientA env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" python3 src/client/client.py
```

What this does:

| Part | Purpose |
|---|---|
| `sudo` | Namespace operations need root privileges |
| `ip netns exec clientA …` | Runs the program inside the `clientA` namespace, so traffic comes from `192.168.56.10` |
| `env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" …` | Forwards your desktop's display authorisation so the GUI can open |
| `python3 src/client/client.py` | Launches the client GUI |

**Expected result:** a window titled *Network Security - Client* opens with
`Status: Disconnected` in red.

> The GUI must start from your logged-in desktop session so that `$DISPLAY` and `$XAUTHORITY` are
> set. If they are empty, run `echo $DISPLAY` and `echo $XAUTHORITY` in that same terminal first.
> Never disable X access control globally (`xhost +`) to fix this — see
> [14 — Troubleshooting](14-troubleshooting.md).

## Step 5 — Connect

1. Confirm **Server IP** is `192.168.57.10` and **Port** is `5000` (the defaults).
2. **Username:** `student` (the `APP_USERNAME` value).
3. **Password:** the `APP_PASSWORD` value you set on Ubuntu. The characters are masked.
4. Click **Authenticate and Connect**.

**Expected results:**

Client window:

```text
Status: Authenticated and Connected          (green)
[<timestamp>] Authentication successful.
[<timestamp>] Connected to 192.168.57.10:5000
```

Server window:

```text
[<timestamp>] Connection from 192.168.56.10:<port>
[<timestamp>] Authentication successful for student
```

The connection originating from `192.168.56.10` confirms the client really runs inside the
namespace.

## Step 6 — Send a message

1. Type any text in **Message** and click **Send Message**.
2. Watch the client log: `Message sent`, `Sequence number`, `Sender timestamp`,
   `Generated CRC32`, then the server's reply — `Server acknowledgement for sequence N`,
   `Sequence verification: PASS`, `CRC verification: PASS`, `Receiver timestamp`.
3. Watch the server log: `Message received`, `Sequence number`, `Sequence valid: True`,
   `Sender timestamp`, `Receiver timestamp`, `Received CRC32`, `Calculated CRC32`,
   `CRC verification: PASS`.

## Step 7 — Demonstrate error detection

1. Tick **Simulate transmission corruption (testing only)**.
2. Send another message.
3. The client's transmitted text now ends with `[CORRUPTED]`, and both sides report
   `CRC verification: FAIL` — the checksum caught the change, exactly as designed.

Untick the box to return to normal operation.

## Stopping and restarting

- **Client:** close the window (it closes the socket cleanly) or press Ctrl+C in its terminal.
- **Server:** close the window. Because `APP_PORT` keeps the port reusable (`SO_REUSEADDR`), you
  can restart it immediately without waiting.
- To start a fresh session with clean sequence numbers, restart **both** applications — the
  sequence state lives in memory.

## Troubleshooting

| Symptom | See |
|---|---|
| `Authentication rejected` / server logs `Authentication failed.` | Username or password mismatch — check `APP_USERNAME`/`APP_PASSWORD` and the client fields |
| `Connection error: [Errno 111] Connection refused` | Server not running, wrong IP, or wrong port |
| `Connection error: [Errno 2] Name or service not known` | The Server IP field contains an invalid address — correct it and reconnect |
| Connection hangs (no response) | Routing problem — go back to [07 — Network connectivity testing](07-network-testing.md) |
| GUI does not open inside the namespace | Display variables — see [14 — Troubleshooting](14-troubleshooting.md) |
| CRC verification FAIL with the box unticked | Real protocol mismatch — see [11 — CRC32 error detection](11-crc32-error-detection.md) |

Next: [09 — Authentication](09-authentication.md) explains what happened during the connection.
