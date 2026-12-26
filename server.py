# -*- coding: utf-8 -*-
"""로컬 전용 서버: 웹페이지 제공 + '넣기' 버튼의 업로드 처리 (gws 로그인 필요)"""
import json
import shutil
import subprocess
import sys
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from sync import FOLDER_ID

ROOT = Path(__file__).resolve().parent
PORT = 8765
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
MAX_BYTES = 50 * 1024 * 1024
gws = shutil.which("gws.cmd") or shutil.which("gws")


class Handler(SimpleHTTPRequestHandler):
    def reply(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/ping":
            return self.reply(200, {"upload": True})
        super().do_GET()

    def do_POST(self):
        # 다른 웹사이트가 내 드라이브에 몰래 올리지 못하게 Host 와 전용 헤더를 검사
        if self.path != "/api/upload" or self.headers.get("Host") not in HOSTS \
                or self.headers.get("X-AI-Room") != "upload":
            return self.reply(403, {"error": "허용되지 않은 요청"})
        name = Path(unquote(self.headers.get("X-Filename", ""))).name
        size = int(self.headers.get("Content-Length", 0))
        if not name or name.startswith((".", "-")) or "client_secret" in name.lower():
            return self.reply(400, {"error": "올릴 수 없는 파일 이름"})
        if not 0 < size <= MAX_BYTES:
            return self.reply(400, {"error": "파일은 1바이트 이상 50MB 이하"})

        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "upload.bin").write_bytes(self.rfile.read(size))
            meta = {"name": name, "parents": [FOLDER_ID]}
            r = subprocess.run([gws, "drive", "files", "create", "--params", '{"fields":"id,name"}',
                                "--json", json.dumps(meta), "--upload", "upload.bin"],
                               cwd=tmp, capture_output=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout, r.stderr, file=sys.stderr)
            return self.reply(502, {"error": "Drive 업로드 실패 (gws 로그인 확인)"})
        sync = subprocess.run([sys.executable, str(ROOT / "sync.py")], capture_output=True)
        self.reply(200, {**json.loads(r.stdout), "synced": sync.returncode == 0})


if __name__ == "__main__":
    print(f"http://127.0.0.1:{PORT}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=str(ROOT))).serve_forever()
