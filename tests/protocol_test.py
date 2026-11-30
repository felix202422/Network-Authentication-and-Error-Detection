#!/usr/bin/env python3
"""Protocol conformance test for src/server/server.py.

Run a server first (with APP_USERNAME and APP_PASSWORD set), then:

    python3 tests/protocol_test.py

The script uses only the Python standard library. It connects over TCP, performs a real
challenge-response authentication, exchanges message frames and checks the returned
acknowledgements. Each check prints [PASS] or [FAIL]; a non-zero exit status means at
least one check failed.

Environment variables (all optional):
    TEST_HOST     server address (default 127.0.0.1)
    TEST_PORT     server port (default 5000)
    APP_USERNAME  username expected by the server (default student)
    APP_PASSWORD  password configured on the server (default lab-demo-pass)

This is an educational lab test, not a security audit of the application.
"""

import hashlib
import hmac
import json
import os
import socket
import sys
import zlib

HOST = os.getenv("TEST_HOST", "127.0.0.1")
PORT = int(os.getenv("TEST_PORT", "5000"))
USERNAME = os.getenv("APP_USERNAME", "student")
PASSWORD = os.getenv("APP_PASSWORD", "lab-demo-pass")
ITERATIONS = 200000

failures = []


def check(name, condition, detail=""):
    """Print one test result and remember failures."""
    status = "PASS" if condition else "FAIL"
    suffix = f" -> {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    if not condition:
        failures.append(name)


def connect():
    sock = socket.create_connection((HOST, PORT), timeout=10)
    return sock, sock.makefile("r", encoding="utf-8")


def send(sock, data):
    sock.sendall((json.dumps(data) + "\n").encode("utf-8"))


def read(reader):
    line = reader.readline()
    if not line:
        raise ConnectionError("server closed the connection")
    return json.loads(line)


def calculate_crc(payload):
    """Same canonical JSON rule used by client.py and server.py."""
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return f"{zlib.crc32(raw) & 0xffffffff:08x}"


def proof_for(password, challenge):
    salt = bytes.fromhex(challenge["salt"])
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, challenge["iterations"])
    return hmac.new(key, challenge["nonce"].encode(), hashlib.sha256).hexdigest()


def main():
    print(f"Testing server at {HOST}:{PORT}\n")

    # 1. A wrong password must be rejected and the connection closed.
    sock, reader = connect()
    challenge = read(reader)
    check("challenge type", challenge.get("type") == "challenge", challenge.get("type"))
    check("iteration count", challenge.get("iterations") == ITERATIONS, challenge.get("iterations"))
    send(sock, {"username": USERNAME, "proof": proof_for("wrong-password", challenge)})
    result = read(reader)
    check("wrong password rejected", result.get("success") is False, result)
    sock.close()

    # 2. Correct credentials unlock the message protocol.
    sock, reader = connect()
    challenge = read(reader)
    send(sock, {"username": USERNAME, "proof": proof_for(PASSWORD, challenge)})
    result = read(reader)
    check("valid authentication accepted", result.get("success") is True, result)

    # 3. Two intact messages: sequence PASS and CRC PASS.
    for sequence, text in ((1, "hello lab"), (2, "second message")):
        payload = {
            "sequence": sequence,
            "sender_timestamp": "2026-01-01T00:00:00.000+00:00",
            "message": text,
        }
        send(sock, {"type": "message", "payload": payload, "crc32": calculate_crc(payload)})
        ack = read(reader)
        check(f"acknowledgement for sequence {sequence}", ack.get("sequence") == sequence, ack)
        check(f"sequence PASS on message {sequence}", ack.get("sequence_valid") is True, ack)
        check(f"CRC PASS on message {sequence}", ack.get("crc_valid") is True, ack)
        check(f"receiver timestamp on message {sequence}", bool(ack.get("receiver_timestamp")),
              ack.get("receiver_timestamp"))

    # 4. Corruption like the GUI checkbox: checksum before the change.
    payload3 = {
        "sequence": 3,
        "sender_timestamp": "2026-01-01T00:00:02.000+00:00",
        "message": "tamper me",
    }
    crc3 = calculate_crc(payload3)
    transmitted = dict(payload3)
    transmitted["message"] += " [CORRUPTED]"
    send(sock, {"type": "message", "payload": transmitted, "crc32": crc3})
    ack = read(reader)
    check("sequence PASS on message 3", ack.get("sequence_valid") is True, ack)
    check("CRC FAIL on corrupted message", ack.get("crc_valid") is False, ack)

    # 5. Unexpected sequence number (the GUI always sends the correct one).
    payload4 = {
        "sequence": 99,
        "sender_timestamp": "2026-01-01T00:00:03.000+00:00",
        "message": "out of order",
    }
    send(sock, {"type": "message", "payload": payload4, "crc32": calculate_crc(payload4)})
    ack = read(reader)
    check("sequence FAIL on unexpected number", ack.get("sequence_valid") is False, ack)

    sock.close()

    print()
    if failures:
        print(f"{len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print("All protocol checks passed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, ConnectionError) as error:
        print(f"Could not complete the test: {error}")
        print("Is the server running at the configured host and port?")
        sys.exit(1)
