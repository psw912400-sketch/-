"""내 PC에서만 열리는 입찰 도우미. 실행: python app.py"""
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import calc
import g2b

HERE = Path(__file__).parent
CONFIG = HERE / "config.json"
PORT = 8765


def load_key():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8")).get("service_key", "")
    except (OSError, ValueError):
        return ""


def handle(path, body):
    if path == "/api/calc":
        return calc.analyze(*(float(body.get(k) or d) for k, d in (
            ("base", 0), ("rate", 0), ("a", 0), ("low", -2), ("high", 2))))
    if path == "/api/key":
        CONFIG.write_text(json.dumps({"service_key": body.get("key", "").strip()}), encoding="utf-8")
        return {"ok": True}
    key = load_key()
    if not key:
        raise ValueError("먼저 공공데이터포털 인증키를 저장하세요.")
    if path == "/api/search":
        words = [w.strip() for w in body.get("keywords", "").split(",") if w.strip()]
        if not words:
            raise ValueError("검색어를 입력하세요.")
        days = min(max(int(body.get("days") or 7), 1), 60)
        return {"items": g2b.search(key, words, body.get("region", "").strip(), days)}
    if path == "/api/basis":
        return {"item": g2b.basis_amount(key, body["bidNtceNo"])}
    raise ValueError("알 수 없는 요청")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, content, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def local(self):
        # 다른 웹사이트가 이 프로그램을 호출하지 못하게 주소를 확인한다.
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        if not self.local() or self.path != "/":
            return self.send(404, b"not found", "text/plain")
        self.send(200, (HERE / "ui.html").read_bytes(), "text/html")

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.send(403, b"{}")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            result, code = handle(self.path, body), 200
        except (ValueError, KeyError, g2b.ApiError) as e:
            result, code = {"error": str(e)}, 400
        self.send(code, json.dumps(result, ensure_ascii=False).encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print("입찰 도우미 실행 중:", url, "\n종료하려면 이 창을 닫으세요.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    server.serve_forever()
