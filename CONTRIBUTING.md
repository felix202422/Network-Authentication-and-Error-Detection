# Contributing to Network Authentication and Error Detection System

Thank you for helping improve this educational project. Contributions that make the lab easier to
understand or reproduce are especially welcome.

## Ground rules

- Keep the project beginner-friendly: explain *why*, not just *what*.
- Preserve the working implementation. Do not redesign the protocol or change lab addresses without
  a clear technical reason and matching documentation updates.
- Never commit real passwords, tokens, private keys or personal data. Use lab-only credentials.
- Never fabricate screenshots or test results. If you have not observed a test, leave it unchecked.
- Only add technology badges for technologies the project actually uses.

## Reporting a bug

Open a GitHub issue and include:

1. **What you expected** and **what happened instead**.
2. The exact commands you ran and on which VM (Kali or Ubuntu).
3. Relevant excerpts from the client/server logs — with credentials redacted.
4. Your environment: host OS, hypervisor, Kali and Ubuntu versions, Python version.
5. Output of `bash scripts/kali-diagnostics.sh` or `bash scripts/ubuntu-diagnostics.sh`, as relevant.

For security problems, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Suggesting a change

1. Fork the repository and create a topic branch, for example
   `git checkout -b docs/clarify-router-steps`.
2. Make small, focused commits with clear messages.
3. Update the relevant document(s) in `docs/` and, when behaviour changes, the README.
4. Run the checks below.
5. Open a pull request describing what changed and how you verified it.

## Development setup

The applications have no third-party Python dependencies:

```bash
git clone https://github.com/felix202422/Network-Authentication-and-Error-Detection.git
cd Network-Authentication-and-Error-Detection
python3 -m py_compile src/client/client.py src/server/server.py
```

To run the applications you still need `python3`, `python3-tk`, and the network described in
[docs/03–08](docs/03-virtual-machine-setup.md).

## Checks before opening a pull request

- [ ] `python3 -m py_compile src/client/client.py src/server/server.py` succeeds.
- [ ] The automated protocol test passes against a running server:
      `APP_USERNAME=student APP_PASSWORD=lab-demo-pass python3 tests/protocol_test.py`.
- [ ] Markdown links to files under `docs/` and `screenshots/` resolve.
- [ ] Mermaid diagrams still use valid syntax.
- [ ] No credentials or secrets appear in the diff.
- [ ] New commands were tested or clearly marked as untested guidance.

## Style

- **Python:** follow PEP 8 conventions where practical, keep names descriptive, and prefer the
  standard library — adding a dependency must be justified in the pull request.
- **Markdown:** use clear headings, short paragraphs and tables for comparisons. Put commands in
  fenced `bash` blocks and label whether they run on Kali or Ubuntu.
- **Terminology:** use the words in [docs/15-glossary.md](docs/15-glossary.md) consistently (for
  example "CRC32", "sequence number", "acknowledgement").
- **Screenshots:** store them under `screenshots/`, use relative links, and never replace a real
  capture with an invented one.

## Scope of changes

Good first contributions include fixing unclear instructions, adding expected outputs, improving
troubleshooting steps, expanding the checklist, and adding genuinely captured screenshots.

Larger changes (TLS, keyed integrity, different authentication protocol, persistence
configuration) are welcome as proposals first so the teaching goals and documentation can be
planned together. See [SECURITY.md](SECURITY.md) for the project's current security limits.

By contributing you agree that your work is licensed under the project's
[MIT licence](LICENSE).
