# AI 자료실

Google Drive `ai` 폴더와 Google 슬라이드를 보여 주는 정적 웹페이지.

```bash
python sync.py                                # ai 폴더 목록 갱신
python server.py                              # 로컬 실행 -> http://127.0.0.1:8765 ('넣기' 업로드 가능)
```

GitHub Pages 에서는 '파일 넣기' 버튼이 업로드 대신 Drive 폴더를 연다.

## Git 에 올릴 때

- **이 `web` 폴더만** 저장소로 올린다. 상위 폴더에는 비밀 키(`client_secret.json`)가 있다.
- `files.json` 의 파일 이름과 링크는 공개 저장소에서 누구나 볼 수 있다.
- GitHub Pages 에서는 `sync.py` 가 자동 실행되지 않는다. 로컬에서 실행한 뒤 `files.json` 을 커밋한다.
