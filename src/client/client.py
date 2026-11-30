import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
import json
import hashlib
import hmac
import zlib
from datetime import datetime, timezone

SERVER_HOST = "192.168.57.10"
SERVER_PORT = 5000


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def send_json(conn, data):
    conn.sendall((json.dumps(data) + "\n").encode("utf-8"))


def read_json(reader):
    line = reader.readline()
    if not line:
        raise ConnectionError("Server disconnected")
    return json.loads(line)


def calculate_crc(payload):
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return f"{zlib.crc32(raw) & 0xffffffff:08x}"


class NetworkClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Security - Client")
        self.root.geometry("760x620")
        self.connection = None
        self.reader = None
        self.sequence = 1
        self.connected = False

        tk.Label(
            root, text="NETWORK SECURITY CLIENT",
            font=("Arial", 18, "bold")
        ).pack(pady=12)
        self.status = tk.Label(
            root, text="Status: Disconnected",
            fg="red", font=("Arial", 11, "bold")
        )
        self.status.pack()

        form = tk.Frame(root)
        form.pack(pady=10)
        tk.Label(form, text="Server IP:").grid(row=0, column=0)
        self.server_ip = tk.Entry(form, width=25)
        self.server_ip.insert(0, SERVER_HOST)
        self.server_ip.grid(row=0, column=1, padx=5)
        tk.Label(form, text="Port:").grid(row=0, column=2)
        self.server_port = tk.Entry(form, width=8)
        self.server_port.insert(0, str(SERVER_PORT))
        self.server_port.grid(row=0, column=3, padx=5)

        tk.Label(form, text="Username:").grid(row=1, column=0, pady=6)
        self.username = tk.Entry(form, width=25)
        self.username.insert(0, "student")
        self.username.grid(row=1, column=1, padx=5)
        tk.Label(form, text="Password:").grid(row=1, column=2)
        self.password = tk.Entry(form, width=20, show="*")
        self.password.grid(row=1, column=3, padx=5)

        self.connect_button = tk.Button(
            root, text="Authenticate and Connect", command=self.connect_server
        )
        self.connect_button.pack(pady=8)
        tk.Label(root, text="Message:").pack()
        self.message = tk.Entry(root, width=65)
        self.message.pack(pady=6)
        self.corrupt = tk.BooleanVar()
        tk.Checkbutton(
            root, text="Simulate transmission corruption (testing only)",
            variable=self.corrupt
        ).pack()
        self.send_button = tk.Button(
            root, text="Send Message", command=self.send_message, state=tk.DISABLED
        )
        self.send_button.pack(pady=8)
        tk.Label(root, text="Communication Log:").pack()
        self.log = scrolledtext.ScrolledText(root, width=90, height=20)
        self.log.pack(padx=12, pady=10, fill="both", expand=True)
        self.root.protocol("WM_DELETE_WINDOW", self.close_client)

    def write_log(self, message):
        def update():
            self.log.insert(tk.END, f"[{timestamp()}] {message}\n")
            self.log.see(tk.END)
        self.root.after(0, update)

    def connect_server(self):
        host = self.server_ip.get().strip()
        username = self.username.get().strip()
        password = self.password.get()
        port_text = self.server_port.get().strip()
        if not host or not username or not password:
            messagebox.showwarning(
                "Missing information", "Enter the server address, username and password."
            )
            return
        try:
            port = int(port_text)
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid port", "Enter a valid port number.")
            return

        self.connect_button.config(state=tk.DISABLED)
        threading.Thread(
            target=self.connect_thread,
            args=(host, port, username, password),
            daemon=True
        ).start()

    def connect_thread(self, host, port, username, password):
        try:
            conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            conn.settimeout(15)
            conn.connect((host, port))
            reader = conn.makefile("r", encoding="utf-8")
            challenge = read_json(reader)
            if challenge.get("type") != "challenge":
                raise ConnectionError("Invalid server challenge")

            salt = bytes.fromhex(challenge["salt"])
            nonce = challenge["nonce"]
            iterations = int(challenge["iterations"])
            key = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), salt, iterations
            )
            proof = hmac.new(key, nonce.encode(), hashlib.sha256).hexdigest()
            send_json(conn, {"username": username, "proof": proof})
            result = read_json(reader)

            if not result.get("success"):
                conn.close()
                self.write_log("Authentication rejected.")
                self.root.after(0, lambda: self.connect_button.config(state=tk.NORMAL))
                return

            conn.settimeout(None)
            self.connection = conn
            self.reader = reader
            self.connected = True
            self.write_log("Authentication successful.")
            self.write_log(f"Connected to {host}:{port}")
            self.root.after(
                0, lambda: self.status.config(
                    text="Status: Authenticated and Connected", fg="green"
                )
            )
            self.root.after(0, lambda: self.send_button.config(state=tk.NORMAL))
        except Exception as error:
            self.write_log(f"Connection error: {error}")
            self.root.after(
                0, lambda: self.status.config(text="Status: Connection failed", fg="red")
            )
            self.root.after(0, lambda: self.connect_button.config(state=tk.NORMAL))

    def send_message(self):
        message = self.message.get().strip()
        if not message or not self.connected:
            return
        sequence = self.sequence
        payload = {
            "sequence": sequence,
            "sender_timestamp": timestamp(),
            "message": message
        }
        crc = calculate_crc(payload)
        transmitted_payload = payload.copy()
        if self.corrupt.get():
            transmitted_payload["message"] += " [CORRUPTED]"
        frame = {"type": "message", "payload": transmitted_payload, "crc32": crc}
        self.send_button.config(state=tk.DISABLED)
        self.sequence += 1
        self.message.delete(0, tk.END)
        threading.Thread(
            target=self.transmit_message, args=(frame, sequence, crc), daemon=True
        ).start()

    def transmit_message(self, frame, sequence, crc):
        try:
            send_json(self.connection, frame)
            self.write_log(f"Message sent: {frame['payload']['message']}")
            self.write_log(f"Sequence number: {sequence}")
            self.write_log(f"Sender timestamp: {frame['payload']['sender_timestamp']}")
            self.write_log(f"Generated CRC32: {crc}")
            ack = read_json(self.reader)
            self.write_log(f"Server acknowledgement for sequence {ack.get('sequence')}")
            self.write_log(
                f"Sequence verification: {'PASS' if ack.get('sequence_valid') else 'FAIL'}"
            )
            self.write_log(
                f"CRC verification: {'PASS' if ack.get('crc_valid') else 'FAIL'}"
            )
            self.write_log(f"Receiver timestamp: {ack.get('receiver_timestamp')}")
        except Exception as error:
            self.connected = False
            self.write_log(f"Transmission error: {error}")
            self.root.after(
                0, lambda: self.status.config(text="Status: Disconnected", fg="red")
            )
        finally:
            self.root.after(
                0, lambda: self.send_button.config(
                    state=tk.NORMAL if self.connected else tk.DISABLED
                )
            )

    def close_client(self):
        self.connected = False
        if self.connection:
            try:
                self.connection.close()
            except OSError:
                pass
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = NetworkClient(window)
    window.mainloop()
