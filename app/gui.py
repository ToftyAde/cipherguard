import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from sims import email as semail, signatures as ssign, vpn as svpn
from comparison import run_suite
from report_export import build_report

APP = tk.Tk()
APP.title("CipherGuard — Sentinel of Secrets")
APP.geometry("980x600")

BASE = Path(__file__).resolve().parents[0]
ASSETS = BASE / "assets"; ASSETS.mkdir(exist_ok=True, parents=True)
KEYS   = ASSETS / "keys"; KEYS.mkdir(exist_ok=True, parents=True)
SAMPLE = ASSETS / "sample"; SAMPLE.mkdir(exist_ok=True, parents=True)

status = tk.StringVar(value="Ready.")

def pick_file():
    p = filedialog.askopenfilename(title="Pick file")
    return Path(p) if p else None

def toast(msg, ok=True):
    status.set(("✅ " if ok else "❌ ") + msg)
    console.insert("end", status.get() + "\n")
    console.see("end")

# Layout
APP.grid_columnconfigure(0, weight=1)
APP.grid_rowconfigure(0, weight=1)

main = ttk.Frame(APP)
main.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
main.grid_columnconfigure(0, weight=1)
main.grid_rowconfigure(1, weight=1)

title = ttk.Label(main, text="CipherGuard — SRS Demo", font=("Segoe UI", 14, "bold"))
title.grid(row=0, column=0, sticky="w", pady=(0,8))

nb = ttk.Notebook(main)
nb.grid(row=1, column=0, sticky="nsew")

# Tabs
f_email = ttk.Frame(nb); f_sign = ttk.Frame(nb); f_vpn = ttk.Frame(nb); f_util = ttk.Frame(nb)
nb.add(f_email, text="Secure Email"); nb.add(f_sign, text="Digital Signatures")
nb.add(f_vpn, text="VPN Handshake"); nb.add(f_util, text="Utilities")

# Console
console = tk.Text(main, height=8, wrap="word")
console.grid(row=2, column=0, sticky="ew", pady=(8,0))

# --- EMAIL TAB ---
ttk.Label(f_email, text="OpenSSL RSA demo (Email confidentiality)", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=8)
ef = ttk.Frame(f_email); ef.pack(anchor="w", padx=10)

def do_rsa_gen():
    ok,_ = semail.rsa_genkeypair(KEYS/"recipient_priv.pem", KEYS/"recipient_pub.pem")
    toast("RSA keypair generated to assets/keys" if ok else "Keygen failed", ok)
ttk.Button(ef, text="Generate RSA Keypair (Recipient)", command=do_rsa_gen).grid(row=0, column=0, padx=4, pady=4)

def do_encrypt():
    src = pick_file()
    if not src: return
    ok = semail.rsa_encrypt(KEYS/"recipient_pub.pem", src, src.with_suffix(".enc"))
    toast(f"Encrypted → {src.with_suffix('.enc').name}" if ok else "Encrypt failed", ok)
ttk.Button(ef, text="Encrypt (with recipient_pub.pem)", command=do_encrypt).grid(row=0, column=1, padx=4, pady=4)

def do_decrypt():
    encp = filedialog.askopenfilename(title="Pick ciphertext (.enc)")
    if not encp: return
    enc = Path(encp)
    out = enc.with_suffix(".dec.txt")
    ok = semail.rsa_decrypt(KEYS/"recipient_priv.pem", enc, out)
    toast(f"Decrypted → {out.name}" if ok else "Decrypt failed", ok)
ttk.Button(ef, text="Decrypt (with recipient_priv.pem)", command=do_decrypt).grid(row=0, column=2, padx=4, pady=4)

# --- SIGNATURE TAB ---
ttk.Label(f_sign, text="Detached signature (integrity + non-repudiation)", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=8)
sf = ttk.Frame(f_sign); sf.pack(anchor="w", padx=10)

def do_sign_gen():
    ok = ssign.rsa_keypair(KEYS/"sender_priv.pem", KEYS/"sender_pub.pem")
    toast("Signer keypair generated" if ok else "Keygen failed", ok)
ttk.Button(sf, text="Generate Signer Keys", command=do_sign_gen).grid(row=0, column=0, padx=4, pady=4)

def do_sign():
    src = pick_file()
    if not src: return
    ok = ssign.sign_detached(KEYS/"sender_priv.pem", src, src.with_suffix(".sig"))
    toast(f"Signed → {src.with_suffix('.sig').name}" if ok else "Sign failed", ok)
ttk.Button(sf, text="Sign File", command=do_sign).grid(row=0, column=1, padx=4, pady=4)

def do_verify():
    src = pick_file()
    if not src: return
    sig = Path(src).with_suffix(".sig")
    if not sig.exists():
        messagebox.showerror("Missing", f"{sig.name} not found next to file.")
        return
    ok = ssign.verify_detached(KEYS/"sender_pub.pem", src, sig)
    toast("Signature valid" if ok else "Signature INVALID", ok)
ttk.Button(sf, text="Verify Signature", command=do_verify).grid(row=0, column=2, padx=4, pady=4)

# --- VPN/TLS TAB ---
ttk.Label(f_vpn, text="TLS handshake demo (OpenSSL s_server/s_client)", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=8)
vf = ttk.Frame(f_vpn); vf.pack(anchor="w", padx=10)

_cert = ASSETS/"server.crt"; _key = ASSETS/"server.key"

def make_cert():
    ok = svpn.make_tls_selfsigned(_cert, _key)
    toast("Self-signed server cert ready" if ok else "Cert failed", ok)
def start_srv():
    ok, msg = svpn.start_tls_server(_cert, _key)
    toast(msg, ok)
def stop_srv():
    ok = svpn.stop_tls_server(); toast("Server stopped", ok)
def connect_cli():
    ok, out, _ = svpn.client_connect()
    # we also log internally; show a short message to console
    toast("Client connected (see outputs/logs/session.jsonl)" if ok else "Client failed", ok)

for i,(label,fn) in enumerate([
    ("Make Self-Signed Cert", make_cert),
    ("Start TLS Server :4443", start_srv),
    ("Stop TLS Server", stop_srv),
    ("Client Connect", connect_cli),
]):
    ttk.Button(vf, text=label, command=fn).grid(row=0, column=i, padx=4, pady=4)

# --- UTILITIES TAB ---
uf = ttk.Frame(f_util); uf.pack(anchor="w", padx=10, pady=8)

def on_run_comparison():
    try:
        res = run_suite()
        toast("[Comparison] Completed. Items: %d" % len(res["items"]))
        toast(res["conclusion"])
    except Exception as e:
        toast(f"[Comparison] Error: {e}", ok=False)

ttk.Button(uf, text="Run Comparison (RSA vs AES bulk)", command=on_run_comparison).grid(row=0, column=0, padx=6, pady=6, sticky="w")

def on_export_report():
    try:
        path = build_report()
        toast(f"[Report] Exported → {path}")
    except Exception as e:
        toast(f"[Report] Error: {e}", ok=False)

ttk.Button(uf, text="Export HTML Report", command=on_export_report).grid(row=0, column=1, padx=6, pady=6, sticky="w")

# Status bar
bar = ttk.Frame(APP); bar.grid(row=1, column=0, sticky="ew")
ttk.Label(bar, textvariable=status).pack(anchor="w", padx=8, pady=6)

APP.mainloop()
