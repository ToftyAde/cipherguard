# CipherGuard — SRS-Complete Demo

This package ships a runnable GUI that demonstrates:
- Secure Email (PKE) via OpenSSL
- Digital Signatures (detached) via OpenSSL
- VPN/TLS Handshake simulation (OpenSSL s_server/s_client)
- A Comparison module (RSA vs AES bulk + sign/verify timings)
- One-click Report export (HTML) with diagrams + logs

## Quick Start

### Windows
```bat
py -3 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python cipherguard/app/gui.py
```

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 cipherguard/app/gui.py
```

In the GUI:
1. Run any simulations (Email/Signatures/TLS).
2. Click **Run Comparison**.
3. Click **Export HTML Report** and open `cipherguard/app/outputs/report.html`.
