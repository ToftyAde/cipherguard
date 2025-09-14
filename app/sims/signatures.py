import subprocess, json, time, pathlib, shlex

BASE = pathlib.Path(__file__).resolve().parents[1]
LOG_FILE = BASE / "outputs" / "logs" / "session.jsonl"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

def _log(cmd, rc, out, err, t0):
    rec = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "module": "signatures",
        "cmd": cmd, "rc": rc,
        "stdout": (out or "")[-500:], "stderr": (err or "")[-500:],
        "dur_ms": int((time.time()-t0)*1000),
    }
    LOG_FILE.write_text((LOG_FILE.read_text(encoding="utf-8") if LOG_FILE.exists() else "") + json.dumps(rec) + "\n", encoding="utf-8")
    return rc == 0

def _run(args):
    t0=time.time()
    p = subprocess.run(args, capture_output=True, text=True)
    return _log(" ".join(map(shlex.quote,args)), p.returncode, p.stdout, p.stderr, t0)

def rsa_keypair(priv_pem, pub_pem):
    ok = _run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(priv_pem)])
    if not ok: return False
    return _run(["openssl","rsa","-in",str(priv_pem),"-pubout","-out",str(pub_pem)])

def sign_detached(priv_pem, msg, sig_path):
    return _run(["openssl","dgst","-sha256","-sign",str(priv_pem),"-out",str(sig_path),str(msg)])

def verify_detached(pub_pem, msg, sig_path):
    return _run(["openssl","dgst","-sha256","-verify",str(pub_pem),"-signature",str(sig_path),str(msg)])
