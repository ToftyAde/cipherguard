import subprocess, json, time, pathlib, shlex

BASE = pathlib.Path(__file__).resolve().parents[1]
LOGS = BASE / "outputs" / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOGS / "session.jsonl"

def _log(cmd, rc, out, err, t0):
    rec = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "module": "email",
        "cmd": cmd,
        "rc": rc,
        "stdout": (out or "")[-500:],
        "stderr": (err or "")[-500:],
        "dur_ms": int((time.time()-t0)*1000),
    }
    LOG_FILE.write_text(
        (LOG_FILE.read_text(encoding="utf-8") if LOG_FILE.exists() else "") +
        json.dumps(rec) + "\n",
        encoding="utf-8"
    )
    return rc == 0, out, err

def _run(args:list[str]):
    t0 = time.time()
    p = subprocess.run(args, capture_output=True, text=True)
    return _log(" ".join(shlex.quote(a) for a in args), p.returncode, p.stdout, p.stderr, t0)

def rsa_genkeypair(priv_pem, pub_pem):
    ok1, *_ = _run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(priv_pem)])
    if not ok1: return False, "keygen failed"
    ok2, *_ = _run(["openssl","rsa","-in",str(priv_pem),"-pubout","-out",str(pub_pem)])
    return (ok1 and ok2), None

def rsa_encrypt(pub_pem, infile, outfile):
    return _run(["openssl","pkeyutl","-encrypt","-pubin","-inkey",str(pub_pem),"-in",str(infile),"-out",str(outfile)])[0]

def rsa_decrypt(priv_pem, infile, outfile):
    return _run(["openssl","pkeyutl","-decrypt","-inkey",str(priv_pem),"-in",str(infile),"-out",str(outfile)])[0]
