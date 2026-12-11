# Claude 작업 메모

## 쇼츠: Claude가 내용 → Codex가 그림 → 편집기에서 영상
- 새 쇼츠 요청을 받으면 `shorts/EP###_제목/episode.json`을 쓴다 (기존 번호 다음 번호).
  - 형식은 `shorts/EP001_서현역_헬스장/episode.json` 그대로: `title`, `series`, `style`, `dim`, `cuts[]`(`kind` hook|number|bars|compare|text|outro, `dur`, `head`, `big`, `sub`, `rows`, `nar`, `tts`, `src`, `img`)
  - `img`는 Codex가 그릴 장면 설명: 한국어 한두 문장, 글자·숫자·로고·실제 상호 없이, 분위기와 피사체만
  - 숫자는 원본 자료와 대조하고 컷마다 `src`에 출처·기준 시점. 6컷 35~50초. 투자 권유·상호 비하 금지
- 그다음 `node tools/shorts_editor/make_request.mjs shorts/EP###_제목` → `그림요청.json` 생성, 커밋·푸시
- 그림 생성 규칙은 `AGENTS.md`(Codex용)에 있다. 그림 스타일을 바꾸려면 episode.json의 `style`만 고친다
- 그림은 Claude가 직접 만든다: `NODE_USE_ENV_PROXY=1 node tools/shorts_editor/make_images.mjs shorts/EP###_제목` (OpenAI 키는 클라우드 환경 「my-drive 블로그·쇼츠」에 저장됨, 값은 볼 수 없음). 결과 `images/cutNN.png` 확인 후 커밋·푸시. 실패하면 Codex(AGENTS.md)나 Canva로 대신
