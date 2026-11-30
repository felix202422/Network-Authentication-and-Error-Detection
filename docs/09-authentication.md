# 9. Authentication

The application authenticates with a **challenge–response** exchange: the server challenges the
client to prove it knows the password, and the proof — never the password itself — crosses the
network.

## The exchange, step by step

```mermaid
sequenceDiagram
    participant C as Kali client
    participant S as Ubuntu server
    C->>S: TCP connection to 192.168.57.10 port 5000
    S->>C: challenge: salt, nonce, iterations
    C->>C: key = PBKDF2-HMAC-SHA256 password, salt, iterations
    C->>C: proof = HMAC-SHA256 key over nonce
    C->>S: username, proof
    S->>S: derive the same key and proof, compare in constant time
    S->>C: auth_result: success true or false
```

1. **Challenge.** As soon as the connection opens, the server generates a fresh random
   **salt** (16 bytes, sent as 32 hexadecimal characters) and a random **nonce**
   (32 bytes, sent as 64 hexadecimal characters), plus its PBKDF2 iteration count. It sends all
   three to the client.

2. **Key derivation on the client.** The client runs PBKDF2-HMAC-SHA256 over the password the user
   typed, using the received salt and iteration count. Both sides therefore derive the *same* key
   from the *same* password, without the password ever travelling.

3. **Proof.** The client computes HMAC-SHA256 of the nonce using that key and sends back only the
   username and this proof.

4. **Verification on the server.** The server derives the key from the password it was configured
   with (`APP_PASSWORD`), recomputes the expected proof for the same nonce, and compares the two
   with `hmac.compare_digest` — a comparison that takes the same time regardless of how close the
   values are.

5. **Result.** The server replies `{"type": "auth_result", "success": true}` or `success: false`,
   logs the outcome, and closes the connection on failure.

Because the salt and nonce are random on every connection, a captured proof from an earlier session
cannot be replayed against a new one.

## What actually travels on the wire

Each message is one line of JSON (newline-delimited). The three authentication frames look like
this (values shortened):

```json
{"type":"challenge","salt":"8f3c…32 hex characters…","nonce":"a19e…64 hex characters…","iterations":200000}
{"username":"student","proof":"64 hex characters"}
{"type":"auth_result","success":true}
```

## Where the credentials come from

- **Server side:** `APP_USERNAME` and `APP_PASSWORD` environment variables — read at startup,
  never written in the source code, never committed.
- **Client side:** typed into the GUI by the user. The password field masks the characters.

Never hard-code real credentials, and never print the password while debugging.

## Known limitations

- The exchange proves knowledge of the password but does **not** encrypt anything afterwards: all
  later messages travel as plain JSON over TCP.
- The server holds the configured password in memory in clear text for comparison; a production
  service would store a slow password hash instead.
- There is no rate limiting or lockout, so repeated guessing is not prevented.

A production design would combine this with TLS and a well-reviewed authentication protocol (for
example, mutual TLS or a PAKE-based design). See the root README's
[Security considerations](../README.md#security-considerations).

Next: [10 — Sequence numbers](10-sequence-numbers.md).
