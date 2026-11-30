# Security policy

## Project status

This repository is an **educational lab project**. It demonstrates network concepts on isolated
virtual machines; it is **not** designed, reviewed or maintained for production use. Do not deploy
it on a public network or use it to protect real information.

## Supported versions

| Version | Supported |
|---|---|
| Current repository state | Yes — fixes and documentation improvements welcome |
| Earlier snapshots | No |

## Reporting a vulnerability

Please **do not open a public issue** for a security problem. Instead use GitHub's private
[vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
feature on this repository, or contact the maintainer privately through GitHub.

Include:

- the affected file(s) and line(s), if known;
- a description of the impact in this lab context;
- steps to reproduce, using lab-only credentials.

Please allow time for a response before disclosing the issue publicly.

## Known limitations (current design)

These are intentional teaching trade-offs, not hidden defects:

1. **No TLS.** Application data, including the authentication exchange, is plain JSON over TCP.
   Anyone able to observe the traffic can read it.
2. **CRC32 is not cryptographic.** It detects many accidental changes but can be recomputed by an
   attacker. It must not be used for integrity against malicious modification.
3. **Session proof is not session security.** A correct challenge–response proves knowledge of the
   password at connection time; subsequent messages are neither encrypted nor authenticated with a
   key.
4. **Credentials in environment variables.** The server reads `APP_USERNAME` and `APP_PASSWORD` at
   startup. They are not stored in the repository, but they are visible to the process environment
   on that machine.
5. **No rate limiting or account lockout.** Repeated authentication attempts are not throttled.
6. **No replay protection after authentication.** Message frames are not bound to a session key.

## Safe-lab practices

- Use throwaway, lab-only passwords; never reuse a real one.
- Keep `.env` files and secrets out of Git — `.gitignore` already excludes them.
- Keep the lab networks isolated from production networks and the internet (NAT adapters are only
  for updates).
- Redact passwords and tokens from logs before sharing them in an issue or pull request.
- Capture screenshots from your own VMs; never publish real credentials in an image.

## Future hardening suggestions

- TLS (for example Python's `ssl` module) with certificate verification.
- Keyed HMAC or authenticated encryption for message integrity.
- A well-reviewed authentication protocol instead of a custom proof, with rate limiting.
- Server-side password storage as a salted slow hash rather than the clear-text password.
- Security review and testing before any non-educational deployment.

See the [README's security section](README.md#security-considerations) for the beginner-friendly
explanation of these points.
