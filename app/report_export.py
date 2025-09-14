from __future__ import annotations
import json, datetime, glob, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[0]
OUT  = ROOT / "outputs"
LOGS = OUT / "logs"
OUT.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)

EMAIL_SVG = """
<svg viewBox="0 0 480 120" width="100%" height="120" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="20" width="120" height="80" rx="12" fill="#eef2ff" stroke="#93c5fd"/>
  <text x="70" y="50" text-anchor="middle" font-family="ui-sans-serif" font-size="13">Sender</text>
  <rect x="350" y="20" width="120" height="80" rx="12" fill="#ecfeff" stroke="#67e8f9"/>
  <text x="410" y="50" text-anchor="middle" font-family="ui-sans-serif" font-size="13">Recipient</text>
  <path d="M130,60 L350,60" stroke="#0ea5e9" stroke-width="2" marker-end="url(#a)"/>
  <text x="240" y="50" text-anchor="middle" font-family="ui-sans-serif" font-size="12">Encrypt with Recipient Public Key</text>
  <defs><marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">
    <polygon points="0 0, 8 4, 0 8" fill="#0ea5e9"/></marker></defs>
</svg>
"""

TLS_SVG = """
<svg viewBox="0 0 520 160" width="100%" height="160" xmlns="http://www.w3.org/2000/svg">
  <rect x="20" y="20" width="140" height="110" rx="12" fill="#f0fdf4" stroke="#86efac"/>
  <text x="90" y="50" text-anchor="middle" font-family="ui-sans-serif" font-size="13">Client</text>
  <rect x="360" y="20" width="140" height="110" rx="12" fill="#fef3c7" stroke="#fcd34d"/>
  <text x="430" y="50" text-anchor="middle" font-family="ui-sans-serif" font-size="13">Server</text>
  <path d="M160,70 L360,70" stroke="#2563eb" stroke-width="2" marker-end="url(#a)"/>
  <text x="260" y="60" text-anchor="middle" font-family="ui-sans-serif" font-size="12">Hello + Cert</text>
  <path d="M360,95 L160,95" stroke="#2563eb" stroke-width="2" marker-end="url(#b)"/>
  <text x="260" y="110" text-anchor="middle" font-family="ui-sans-serif" font-size="12">Key Exchange (PKE) → Session Key</text>
  <defs>
    <marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">
      <polygon points="0 0, 8 4, 0 8" fill="#2563eb"/></marker>
    <marker id="b" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">
      <polygon points="8 0, 0 4, 8 8" fill="#2563eb"/></marker>
  </defs>
</svg>
"""

def _read_logs_tail(max_chars:int=40000) -> str:
    items = []
    for p in sorted(LOGS.glob("*")):
        if p.suffix == ".html":
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if len(txt) > max_chars:
                txt = txt[-max_chars:]
            items.append((p.name, txt))
        except Exception as e:
            items.append((p.name, f"[read error: {e}]"))
    html_parts = []
    for name, txt in items:
        html_parts.append(f"<h3>{html.escape(name)}</h3>")
        html_parts.append("<pre>"+html.escape(txt)+"</pre>")
    return "\\n".join(html_parts) if html_parts else "<p>No logs yet.</p>"

def _read_comparison() -> tuple[str, str]:
    comp = LOGS / "comparison.json"
    if not comp.exists():
        return "<p>No comparison results yet.</p>", ""
    data = json.loads(comp.read_text(encoding="utf-8"))
    rows = [f"<tr><td>{html.escape(it['name'])}</td><td>{it['ms']} ms</td><td>{'OK' if it['rc']==0 else 'ERR'}</td></tr>"
            for it in data.get("items", [])]
    table = (
      "<table><thead><tr><th>Operation</th><th>Time</th><th>RC</th></tr></thead>"
      "<tbody>"+ "".join(rows) +"</tbody></table>"
    )
    return table, html.escape(data.get("conclusion",""))

def build_report() -> pathlib.Path:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    table, conclusion = _read_comparison()
    logs_html = _read_logs_tail()

    doc = f"""<!doctype html>
<meta charset="utf-8">
<title>CipherGuard — Simulation Report</title>
<style>
body{{font-family:ui-sans-serif,system-ui;margin:24px;line-height:1.45;background:#fafafa}}
h1,h2{{margin:0 0 8px}}
section{{margin:18px 0;padding:12px 14px;border:1px solid #e5e7eb;border-radius:12px;background:#fff;box-shadow:0 8px 24px rgba(16,24,40,.06)}}
table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #e5e7eb;padding:8px;text-align:left}}
.badge{{display:inline-block;padding:2px 8px;border-radius:999px;background:#eef2ff;color:#1e3a8a;font-size:12px}}
.small{{color:#64748b}}
</style>

<h1>CipherGuard — Full Simulation Report</h1>
<p class="small">Generated: {now}</p>

<section>
  <h2>Visual Overview</h2>
  <div>{EMAIL_SVG}</div>
  <div style="height:8px"></div>
  <div>{TLS_SVG}</div>
</section>

<section>
  <h2>Performance Comparison <span class="badge">SRS</span></h2>
  {table}
  <p style="margin-top:10px">{conclusion}</p>
</section>

<section>
  <h2>Logs (tail)</h2>
  {logs_html}
</section>

<footer class="small">CipherGuard — generated report</footer>
"""
    out = OUT / "report.html"
    out.write_text(doc, encoding="utf-8")
    return out

if __name__ == "__main__":
    p = build_report()
    print(p)
