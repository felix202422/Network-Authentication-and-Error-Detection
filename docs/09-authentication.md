# 9. Authentication

The application uses a challenge-response pattern:

1. Server generates a random 16-byte salt and a fresh nonce.
2. Server sends the salt, nonce, and PBKDF2 iteration count.
3. Client derives a key from the entered password and received salt using PBKDF2-HMAC-SHA256.
4. Client computes an HMAC-SHA256 proof over the nonce.
5. Server derives the same key from its configured password and compares the proof using `hmac.compare_digest`.

The password itself is not sent as the authentication proof.

The server credential is supplied through `APP_USERNAME` and `APP_PASSWORD` environment variables. Do not hardcode real credentials or commit them.

Limitations: this educational challenge-response exchange does not encrypt subsequent TCP messages. A production service should use TLS and a well-reviewed authentication protocol, with proper rate limiting and credential management.
