import os
from datetime import datetime, timezone
from flask import Flask, request, jsonify, Response

app = Flask(__name__)
EVENTS = []

def push(kind, data):
    ev = {"event": kind, "time": datetime.now(timezone.utc).isoformat(), **data}
    EVENTS.append(ev)
    print("EVENT:", ev, flush=True)

@app.route("/")
def home():
    return "FYP Webhook is running"

@app.route("/health")
def health():
    return "ok"

@app.route("/webhook", methods=["POST"])
def webhook():
    d = request.get_json(silent=True) or {}
    push(d.get("event", "UNKNOWN"), d)
    return "OK", 200

@app.route("/portal")
def portal():
    push("PHISH_OPENED", {
        "ip": request.headers.get("CF-Connecting-IP") or request.remote_addr,
        "ua": request.headers.get("User-Agent", ""),
        "token": request.args.get("t", "")
    })
    return Response(PORTAL_HTML, mimetype="text/html")

@app.route("/api/events")
def api_events():
    return jsonify(EVENTS)

@app.route("/game")
def game():
    return Response(GAME_HTML, mimetype="text/html")

PORTAL_HTML = """<!doctype html><html><head><meta charset="utf-8">
<title>NUtech SIM — Sign in</title><style>
body{margin:0;font-family:system-ui,Arial;background:#f2f5f8;display:grid;place-items:center;height:100vh}
.c{background:#fff;padding:34px;border-radius:10px;box-shadow:0 8px 30px #0002;width:330px}
h1{font-size:19px;margin:0 0 4px}p{color:#667;font-size:13px;margin:0 0 18px}
input{width:100%;box-sizing:border-box;padding:10px;margin:0 0 12px;border:1px solid #ccd;border-radius:6px}
button{width:100%;padding:11px;border:0;border-radius:6px;background:#12507b;color:#fff;font-weight:600}
.f{margin-top:14px;font-size:12px;color:#889;text-align:center}</style></head><body>
<div class="c"><h1>NUtech SIM</h1><p>Student &amp; staff portal</p>
<form id="f"><input id="e" type="email" value="victim@nutech-sim.site" required>
<input id="p" type="password" placeholder="Password" required>
<button>Sign in</button></form>
<div class="f">Session expired — please re-authenticate</div></div>
<script>document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();alert('captured')});</script>
</body></html>"""

GAME_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>SIEM</title>
<style>body{font-family:ui-monospace,monospace;background:#0b0f14;color:#c9d1d9;padding:24px}
.row{display:flex;gap:10px;align-items:center;margin:10px 0;font-size:15px}
.dot{width:14px;height:14px;border-radius:50%;background:#30363d}
.on{background:#3fb950}#log{background:#05080b;border:1px solid #21262d;padding:10px;height:260px;
overflow:auto;white-space:pre-wrap;font-size:12px;margin-top:20px}</style></head><body>
<h2 style="color:#7ee787">DOOR 1 — MAIL PIPELINE</h2>
<div class="row"><div class="dot" id="d1"></div>HACKER SENT MAIL</div>
<div class="row"><div class="dot" id="d2"></div>GATEWAY DELIVERED TO VICTIM</div>
<div class="row"><div class="dot" id="d3"></div>VICTIM OPENED LINK</div>
<div id="log"></div>
<script>
async function p(){
 const ev = await fetch('/api/events').then(r=>r.json());
 document.getElementById('d1').className = 'dot' + (ev.some(e=>e.event==='PHISH_SENT')?' on':'');
 document.getElementById('d2').className = 'dot' + (ev.some(e=>e.event==='PHISH_SENT'&&!e.forward_error)?' on':'');
 document.getElementById('d3').className = 'dot' + (ev.some(e=>e.event==='PHISH_OPENED')?' on':'');
 document.getElementById('log').textContent = ev.map(e=>e.time+'  '+e.event+'  '+(e.ip||e.from||'')).join('\\n');
}
p(); setInterval(p,1000);
</script></body></html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
