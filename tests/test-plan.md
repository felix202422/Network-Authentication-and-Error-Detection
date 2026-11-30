# Protocol test plan

- [ ] Server starts and listens on TCP port 5000.
- [ ] Client connects from `192.168.56.10`.
- [ ] Correct credentials are accepted.
- [ ] Incorrect credentials are rejected.
- [ ] First message uses sequence 1.
- [ ] Second message uses sequence 2.
- [ ] Normal message CRC32 verification passes.
- [ ] Deliberate corruption produces CRC32 verification failure.
- [ ] Sender timestamp is present.
- [ ] Receiver timestamp is present.
- [ ] Client receives the server acknowledgement.

Record observed output and attach genuine screenshots. Do not mark a test passed unless you observed it.
