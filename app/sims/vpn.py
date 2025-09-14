# cipherguard/app/sims/vpn.py
import subprocess, time, json, pathlib, shlex, os, signal, shutil

BASE = pathlib.Path(__file__).resolve().parents[1]
ASSETS = BASE / "assets"
LOGS = BASE / "outputs" / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOGS / "session.jsonl"

def _log(cmd, rc, out, err, t0, module="vpn"):
    rec = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "module": module,
        "cmd": cmd,
        "rc": rc,
        "stdout": (out or "")[-500:],
        "stderr": (err or "")[-500:],
        "dur_ms": int((time.time() - t0) * 1000),
    }
    LOG_FILE.write_text(
        (LOG_FILE.read_text(encoding="utf-8") if LOG_FILE.exists() else "") +
        json.dumps(rec) + "\n",
        encoding="utf-8"
    )
    return rc == 0, out, err

# ---------- OpenSSL discovery ----------
def _resolve_openssl() -> str:
    # Prefer env override; then PATH; then common ShiningLight path
    return (
        os.environ.get("OPENSSL_BIN")
        or shutil.which("openssl")
        or r"C:\Program Files\OpenSSL-Win64\bin\openssl.exe"
    )

def _openssl_args(args: list[str]) -> list[str]:
    a = list(args)
    a[0] = _resolve_openssl()
    return a

def _run(args: list[str], timeout_s: float | None = None):
    t0 = time.time()
    argv = _openssl_args(args)
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired as e:
        return _log(" ".join(shlex.quote(x) for x in argv), 124, e.stdout or "", e.stderr or "timeout", t0)
    return _log(" ".join(shlex.quote(x) for x in argv), p.returncode, p.stdout, p.stderr, t0)

# ---------- Config resolution ----------
def _pick_or_make_openssl_conf() -> str:
    # 1) Respect OPENSSL_CONF if it exists
    env_conf = os.environ.get("OPENSSL_CONF")
    if env_conf and pathlib.Path(env_conf).exists():
        return env_conf

    # 2) Common installs (ShiningLight + Git + Unix/macOS)
    candidates = [
        r"C:\Program Files\OpenSSL-Win64\bin\openssl.cfg",     # ShiningLight default
        r"C:\Program Files\OpenSSL-Win64\ssl\openssl.cnf",
        r"C:\Program Files (x86)\OpenSSL-Win32\bin\openssl.cfg",
        r"C:\Program Files (x86)\OpenSSL-Win32\ssl\openssl.cnf",
        r"C:\Program Files\Git\usr\ssl\openssl.cnf",           # Git for Windows
        "/opt/homebrew/etc/openssl@3/openssl.cnf",             # macOS (ARM)
        "/usr/local/etc/openssl@3/openssl.cnf",                # macOS (Intel/Homebrew)
        "/etc/ssl/openssl.cnf",                                # Linux fallback
    ]
    for c in candidates:
        if pathlib.Path(c).exists():
            return c

    # 3) Last resort: write a tiny, safe config (with SAN)
    ASSETS.mkdir(parents=True, exist_ok=True)
    fallback = ASSETS / "openssl.cnf"
    fallback.write_text("""\
[ req ]
default_bits       = 2048
prompt             = no
default_md         = sha256
distinguished_name = dn
x509_extensions    = v3_req

[ dn ]
CN = localhost

[ v3_req ]
basicConstraints = CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = localhost
IP.1  = 127.0.0.1
""", encoding="utf-8")
    return str(fallback)

# ---------- Public API ----------
def make_tls_selfsigned(cert: pathlib.Path, key: pathlib.Path):
    """
    Always pass -config so Windows builds don't guess wrong paths.
    Also log which openssl and which config we picked.
    """
    cfg = _pick_or_make_openssl_conf()
    bin_used = _resolve_openssl()
    _log(f"[info] using openssl={bin_used} conf={cfg}", 0, "", "", time.time(), module="vpn-config")

    # Ensure assets dir exists; remove old files to avoid prompts
    ASSETS.mkdir(parents=True, exist_ok=True)
    try:
        cert.unlink(missing_ok=True)
        key.unlink(missing_ok=True)
    except Exception:
        pass

    args = [
        "openssl", "req", "-x509",
        "-newkey", "rsa:2048",
        "-keyout", str(key),
        "-out", str(cert),
        "-nodes",
        "-days", "1",
        "-subj", "/CN=localhost",
        "-config", cfg,
    ]
    ok, _, _ = _run(args)
    return ok

_server_proc = None

def start_tls_server(cert: pathlib.Path, key: pathlib.Path, port=4443):
    """
    Start s_server in the background; keep handle to stop later.
    """
    global _server_proc
    if _server_proc and _server_proc.poll() is None:
        return True, "already running"

    cmd = _openssl_args([
        "openssl", "s_server",
        "-accept", str(port),
        "-cert", str(cert),
        "-key",  str(key),
        "-www"
    ])
    # Start without waiting; user can click Client Connect next
    _server_proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    return True, f"server pid={_server_proc.pid}"

def stop_tls_server():
    global _server_proc
    if _server_proc:
        try:
            if os.name == "nt":
                _server_proc.terminate()
            else:
                _server_proc.send_signal(signal.SIGINT)
        except Exception:
            pass
    _server_proc = None
    return True

def client_connect(host="127.0.0.1", port=4443):
    """
    Use a short timeout so the GUI never appears frozen if the server isn't running.
    """
    return _run(["openssl", "s_client", "-connect", f"{host}:{port}"], timeout_s=5.0)
