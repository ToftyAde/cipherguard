# Grading Guide (1 page)

- Launch: `python cipherguard/app/gui.py` (after installing requirements).
- Buttons:
  - **Secure Email**: Generate RSA keypair (recipient) → Encrypt → Decrypt.
  - **Digital Signatures**: Generate signer keys → Sign → Verify.
  - **VPN Handshake**: Make self-signed cert → Start TLS Server → Client Connect → Stop.
  - **Utilities**: Run Comparison → Export HTML Report.
- Evidence:
  - `cipherguard/app/outputs/report.html` includes diagrams, timings table, and logs tail.
