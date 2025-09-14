from __future__ import annotations
import os, time, pathlib, subprocess, tempfile, secrets, json, textwrap

ROOT = pathlib.Path(__file__).resolve().parents[0]
OUT  = ROOT / "outputs"
LOGS = OUT / "logs"
OUT.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)

def _run(cmd:list[str]):
    t0=time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt_ms = int((time.time()-t0)*1000)
    return p.returncode, p.stdout, p.stderr, dt_ms

def _write_log(name:str, content:str):
    (LOGS / name).write_text(content, encoding="utf-8")

def run_suite() -> dict:
    results = {"items":[]}
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        msg = td/"msg.bin"; big = td/"big.bin"
        msg.write_bytes(os.urandom(1024))          # 1 KB
        big.write_bytes(os.urandom(10*1024*1024))  # 10 MB

        recip_priv, recip_pub = td/"recip_priv.pem", td/"recip_pub.pem"
        sign_priv,  sign_pub  = td/"sign_priv.pem",  td/"sign_pub.pem"

        rc, out, err, t = _run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(recip_priv)])
        results["items"].append({"name":"RSA keygen (recipient)", "rc":rc, "ms":t})
        _run(["openssl","rsa","-in",str(recip_priv),"-pubout","-out",str(recip_pub)])

        rc, out, err, t = _run(["openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(sign_priv)])
        results["items"].append({"name":"RSA keygen (signer)", "rc":rc, "ms":t})
        _run(["openssl","rsa","-in",str(sign_priv),"-pubout","-out",str(sign_pub)])

        enc = td/"msg.enc"
        rc, out, err, t = _run(["openssl","pkeyutl","-encrypt","-pubin","-inkey",str(recip_pub),"-in",str(msg),"-out",str(enc)])
        results["items"].append({"name":"RSA-2048 encrypt 1KB", "rc":rc, "ms":t})
        dec = td/"msg.dec"
        rc, out, err, t = _run(["openssl","pkeyutl","-decrypt","-inkey",str(recip_priv),"-in",str(enc),"-out",str(dec)])
        results["items"].append({"name":"RSA-2048 decrypt 1KB", "rc":rc, "ms":t})

        key = secrets.token_hex(32)
        iv  = secrets.token_hex(12)
        bulk_enc = td/"big.enc"
        rc, out, err, t = _run(["openssl","enc","-aes-256-gcm","-K",key,"-iv",iv,"-in",str(big),"-out",str(bulk_enc),"-nopad"])
        results["items"].append({"name":"AES-256-GCM encrypt 10MB", "rc":rc, "ms":t})
        bulk_dec = td/"big.dec"
        rc, out, err, t = _run(["openssl","enc","-d","-aes-256-gcm","-K",key,"-iv",iv,"-in",str(bulk_enc),"-out",str(bulk_dec),"-nopad"])
        results["items"].append({"name":"AES-256-GCM decrypt 10MB", "rc":rc, "ms":t})

        sig = td/"msg.sig"
        rc, out, err, t = _run(["openssl","dgst","-sha256","-sign",str(sign_priv),"-out",str(sig),str(msg)])
        results["items"].append({"name":"RSA-2048 sign 1KB", "rc":rc, "ms":t})
        rc, out, err, t = _run(["openssl","dgst","-sha256","-verify",str(sign_pub),"-signature",str(sig),str(msg)])
        results["items"].append({"name":"RSA-2048 verify 1KB", "rc":rc, "ms":t})

    conclusion = textwrap.dedent("""\
      For streaming channels, **VPN/TLS-style hybrid** (PKE just at handshake, then AES for bulk)
      is far faster than using public-key operations for every byte. **Digital signatures** serve a
      different goal (authenticity & non-repudiation for files/messages). Use TLS for confidential
      channels, and signatures for tamper-proof documents/releases.
    """).strip()
    results["conclusion"] = conclusion
    _write_log("comparison.json", json.dumps(results, indent=2))
    return results

if __name__ == "__main__":
    res = run_suite()
    print(json.dumps(res, indent=2))
