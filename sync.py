# -*- coding: utf-8 -*-
"""Drive 의 ai 폴더 목록을 files.json 으로 저장 (gws 로그인 필요)

주의: files.json 을 Git 에 올리면 파일 '이름'과 링크가 공개된다.
"""
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

FOLDER_ID = "1tA-EWKY70G2m3E3Djk0VOnjbixMBsKzq"
OUT = Path(__file__).resolve().parent / "files.json"
TYPES = {
    "application/vnd.google-apps.presentation": "슬라이드",
    "application/vnd.google-apps.document": "문서",
    "application/vnd.google-apps.spreadsheet": "시트",
    "application/vnd.google-apps.folder": "폴더",
    "text/markdown": "마크다운",
}


def main():
    gws = shutil.which("gws.cmd") or shutil.which("gws")
    params = {"q": f"'{FOLDER_ID}' in parents and trashed=false",
              "fields": "files(name,mimeType,modifiedTime,webViewLink)",
              "orderBy": "modifiedTime desc", "pageSize": 100}
    result = subprocess.run([gws, "drive", "files", "list", "--params", json.dumps(params)],
                            capture_output=True, encoding="utf-8")
    if result.returncode:
        raise SystemExit(result.stdout + result.stderr)

    files = [{"name": f["name"], "type": TYPES.get(f["mimeType"], "파일"),
              "modified": f["modifiedTime"][:10], "url": f["webViewLink"]}
             for f in json.loads(result.stdout)["files"]]
    OUT.write_text(json.dumps({"synced": f"{datetime.now():%Y-%m-%d %H:%M}", "files": files},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(files)}개 저장: {', '.join(f['name'] for f in files)}")


if __name__ == "__main__":
    main()
