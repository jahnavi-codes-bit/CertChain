"""CertChain web server (Python standard library only).
Run: python app/server.py   ->  http://localhost:8000
Issuer login password: admin123  (change with environment variable CERTCHAIN_PASSWORD)"""
import json, os, secrets, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from blockchain import Blockchain
from pdfgen import certificate_pdf

bc = Blockchain()
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
PASSWORD = os.environ.get("CERTCHAIN_PASSWORD", "admin123")
PORT = 8000
tokens = set()
AUDIT = os.path.join(os.path.dirname(os.path.abspath(bc.path)), "audit.log")


def audit(action, detail=""):
    with open(AUDIT, "a") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "action": action, "detail": detail}) + "\n")


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype="application/json", code=200, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(json.dumps(obj).encode(), code=code)

    def _authed(self):
        if self.headers.get("X-Token") in tokens:
            return True
        self._json({"error": "Issuer login required"}, 401)
        return False

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        if url.path in ("/", "/login", "/app", "/verify"):
            page = "index.html" if url.path in ("/app", "/verify") else "login.html"
            with open(os.path.join(STATIC, page), "rb") as f:
                self._send(f.read(), "text/html; charset=utf-8")
        elif url.path == "/api/certificate.pdf":
            r = bc.verify(q.get("q", [""])[0])
            if not r["found"] or not r["authentic"]:
                return self._json({"error": "Certificate not found or not authentic"}, 400)
            cid = r["block"]["certificate"]["certificate_id"]
            self._send(certificate_pdf(r["block"]), "application/pdf",
                       extra={"Content-Disposition": f"attachment; filename={cid}.pdf"})
        elif url.path == "/api/chain":
            out = []
            for b in bc.chain:
                d = b.to_dict()
                d["ok"], d["issue"] = bc.check_block(b.index)
                out.append(d)
            self._json(out)
        elif url.path == "/api/stats":
            self._json(bc.stats())
        elif url.path == "/api/validate":
            ok, msg = bc.validate()
            self._json({"valid": ok, "message": msg})
        elif url.path == "/api/verify":
            self._json(bc.verify(q.get("q", [""])[0]))
        elif url.path == "/api/search":
            self._json([b.to_dict() for b in bc.search(q.get("q", [""])[0])])
        elif url.path == "/api/audit":
            if not self._authed():
                return
            rows = []
            if os.path.exists(AUDIT):
                with open(AUDIT) as f:
                    rows = [json.loads(l) for l in f.read().splitlines() if l.strip()]
            self._json(rows[::-1][:200])
        elif url.path == "/api/export":
            body = json.dumps([b.to_dict() for b in bc.chain], indent=2).encode()
            self._send(body, extra={"Content-Disposition": "attachment; filename=certchain_ledger.json"})
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or "{}")
        except ValueError:
            return self._json({"error": "Bad JSON"}, 400)
        if self.path == "/api/login":
            if data.get("password") == PASSWORD:
                t = secrets.token_hex(16)
                tokens.add(t)
                audit("LOGIN", "Issuer logged in")
                return self._json({"token": t})
            audit("LOGIN FAILED", "Wrong password attempt")
            return self._json({"error": "Wrong password"}, 401)
        if self.path == "/api/logout":
            tokens.discard(self.headers.get("X-Token"))
            return self._json({"ok": True})
        if not self._authed():
            return
        if self.path == "/api/issue":
            need = ["name", "roll_no", "course", "grade", "year"]
            if not all(str(data.get(k, "")).strip() for k in need):
                return self._json({"error": "All fields are required"}, 400)
            b = bc.issue_certificate(*[str(data[k]).strip() for k in need])
            audit("ISSUE", f"{b.certificate['certificate_id']} for {b.certificate['name']} (Block #{b.index})")
            self._json(b.to_dict())
        elif self.path == "/api/bulk":
            rows = data.get("rows", [])[:50]
            need = ["name", "roll_no", "course", "grade", "year"]
            ids, skipped = [], 0
            for r in rows:
                if not all(str(r.get(k, "")).strip() for k in need):
                    skipped += 1
                    continue
                ids.append(bc.issue_certificate(*[str(r[k]).strip() for k in need]).certificate["certificate_id"])
            audit("BULK ISSUE", f"{len(ids)} certificates issued, {skipped} skipped")
            self._json({"count": len(ids), "skipped": skipped, "ids": ids})
        elif self.path == "/api/tamper":
            bc.tamper_demo()
            audit("TAMPER DEMO", "Latest block was deliberately modified")
            self._json({"ok": True})
        elif self.path == "/api/reset":
            bc.reset()
            audit("RESET", "Blockchain was reset to genesis block")
            self._json({"ok": True})
        else:
            self._json({"error": "not found"}, 404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"CertChain running at http://localhost:{PORT}  (Ctrl+C to stop)")
    print(f"Issuer password: {PASSWORD}")
    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception:
        pass
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
