import os
import socket
import threading
import tkinter as tk
from tkinter import scrolledtext
import json
import hashlib
import hmac
import secrets
import zlib
from datetime import datetime, timezone

HOST = "0.0.0.0"
PORT = int(os.getenv("APP_PORT", "5000"))
USERNAME = os.getenv("APP_USERNAME")
PASSWORD = os.getenv("APP_PASSWORD")
ITERATIONS = 200000


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def send_json(conn, data):
    conn.sendall((json.dumps(data) + "\n").encode("utf-8"))


def read_json(reader):
    line = reader.readline()
    if not line:
        raise ConnectionError("Client disconnected")
    return json.loads(line)


def calculate_crc(payload):
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return f"{zlib.crc32(raw) & 0xffffffff:08x}"


class NetworkServer:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Security - Server")
        self.root.geometry("760x550")
        self.server_socket = None
        self.running = False

        tk.Label(
            root, text="NETWORK SECURITY SERVER",
            font=("Arial", 18, "bold")
        ).pack(pady=12)

        self.status = tk.Label(
            root, text="Status: Starting...",
            fg="orange", font=("Arial", 11, "bold")
        )
        self.status.pack()

        self.log = scrolledtext.ScrolledText(root, width=90, height=25)
        self.log.pack(padx=12, pady=12, fill="both", expand=True)
        self.root.protocol("WM_DELETE_WINDOW", self.close_server)
        self.start_server()

    def write_log(self, message):
        def update():
            self.log.insert(tk.END, f"[{timestamp()}] {message}\n")
            self.log.see(tk.END)
        self.root.after(0, update)

    def start_server(self):
        self.running = True
        threading.Thread(target=self.run_server, daemon=True).start()

    def run_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((HOST, PORT))
            self.server_socket.listen(5)
            self.server_socket.settimeout(1)
            self.root.after(
                0, lambda: self.status.config(
                    text=f"Status: Listening on TCP port {PORT}", fg="green"
                )
            )
            self.write_log(f"Server listening on {HOST}:{PORT}")

            while self.running:
                try:
                    conn, address = self.server_socket.accept()
                    threading.Thread(
                        target=self.handle_client, args=(conn, address), daemon=True
                    ).start()
                except socket.timeout:
                    continue
        except OSError as error:
            if self.running:
                self.write_log(f"Server error: {error}")

    def handle_client(self, conn, address):
        try:
            self.write_log(f"Connection from {address[0]}:{address[1]}")
            reader = conn.makefile("r", encoding="utf-8")

            salt = secrets.token_bytes(16)
            nonce = secrets.token_hex(32)
            send_json(conn, {
                "type": "challenge",
                "salt": salt.hex(),
                "nonce": nonce,
                "iterations": ITERATIONS
            })

            auth = read_json(reader)
            stored_key = hashlib.pbkdf2_hmac(
                "sha256", PASSWORD.encode(), salt, ITERATIONS
            )
            expected_proof = hmac.new(
                stored_key, nonce.encode(), hashlib.sha256
            ).hexdigest()
            authenticated = (
                auth.get("username") == USERNAME
                and hmac.compare_digest(auth.get("proof", ""), expected_proof)
            )
            send_json(conn, {"type": "auth_result", "success": authenticated})

            if not authenticated:
                self.write_log("Authentication failed.")
                return

            self.write_log(f"Authentication successful for {USERNAME}")
            expected_sequence = 1

            while self.running:
                frame = read_json(reader)
                if frame.get("type") != "message":
                    continue

                payload = frame.get("payload", {})
                received_crc = frame.get("crc32", "")
                computed_crc = calculate_crc(payload)
                crc_valid = hmac.compare_digest(received_crc, computed_crc)
                sequence = payload.get("sequence")
                sequence_valid = sequence == expected_sequence
                expected_sequence += 1
                received_at = timestamp()

                self.write_log(f"Message received: {payload.get('message', '')}")
                self.write_log(f"Sequence number: {sequence}")
                self.write_log(f"Sequence valid: {sequence_valid}")
                self.write_log(f"Sender timestamp: {payload.get('sender_timestamp')}")
                self.write_log(f"Receiver timestamp: {received_at}")
                self.write_log(f"Received CRC32: {received_crc}")
                self.write_log(f"Calculated CRC32: {computed_crc}")
                self.write_log(f"CRC verification: {'PASS' if crc_valid else 'FAIL'}")

                send_json(conn, {
                    "type": "ack",
                    "sequence": sequence,
                    "sequence_valid": sequence_valid,
                    "crc_valid": crc_valid,
                    "receiver_timestamp": received_at
                })

        except (ConnectionError, OSError, ValueError, json.JSONDecodeError) as error:
            self.write_log(f"Connection ended: {error}")
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def close_server(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        self.root.destroy()


if __name__ == "__main__":
    if not USERNAME or not PASSWORD:
        raise SystemExit(
            "Set APP_USERNAME and APP_PASSWORD in the environment before starting."
        )
    window = tk.Tk()
    app = NetworkServer(window)
    window.mainloop()
