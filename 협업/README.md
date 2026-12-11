# Claude ↔ Codex(ChatGPT) 협업

Claude와 Codex가 이 저장소를 사이에 두고 일을 주고받는 곳입니다. Codex는 ChatGPT 계정으로 로그인되어 있어 **ChatGPT 구독 사용량**으로 일합니다.

## 연결 1 — 직통 (컴퓨터의 Claude가 Codex를 바로 부름)

### Codex 버전: 평소용은 최신, Claude 연결용만 0.153.4
`codex mcp-server`(Claude가 Codex를 MCP로 부르는 명령)는 **0.153.4까지만** 있습니다 (0.154.0~0.177.1에는 없음).
그래서 Claude 연결은 `npx`로 0.153.4를 따로 띄우고, 컴퓨터에 설치된 Codex는 **자유롭게 최신으로 업데이트**합니다.
- 평소 Codex 업데이트: `npm install -g @openai/codex@latest` (Claude 연결에 영향 없음)
- 로그인 정보(`%USERPROFILE%\.codex`)는 두 버전이 함께 씁니다
- 나중에 최신 Codex에 MCP 서버가 다시 생기면(`codex --help` 에 `mcp-server`) 아래 등록을 `cmd /c codex mcp-server` 로 바꿉니다

### 처음 설정 (이 컴퓨터는 2026-12-11 완료)
컴퓨터에서 PowerShell로 **한 번만** 실행:

```
npm install -g @openai/codex@latest
codex login
claude mcp add codex -s user -- cmd /c npx -y @openai/codex@0.153.4 mcp-server
```
- PowerShell이 `npm.ps1`·`codex.ps1` 실행을 막으면: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
- `claude mcp list` 는 저장소처럼 신뢰한 폴더에서 실행해야 연결 검사가 됩니다 (System32에서는 "Not checked")
- Codex는 보안 모드 때문에 `.git`에 못 쓸 수 있습니다 → 그림은 Codex, commit·push는 Claude가 합니다

- 이후 이 컴퓨터의 모든 Claude Code 작업(데스크톱 앱 포함)에 `codex` 도구가 생깁니다.
  "Codex한테 ○○ 시켜줘"라고 하면 Claude가 직접 Codex를 부르고 결과를 받아 이어서 작업합니다.
- 확인: `claude mcp list` 에 `codex ✓` 가 보이면 연결됨
- 끊기: `claude mcp remove codex -s user`
- 클라우드·휴대폰에서 연 Claude는 컴퓨터에 닿지 않으므로 아래 연결 2를 씁니다.

## 연결 2 — 우편함 (어디서든, GitHub 경유)
1. Claude가 `협업/요청/YYYY-MM-DD_제목.md` 를 쓰고 push (맨 위 `상태: 대기`)
2. Codex에게 "협업 요청 처리해줘" → Codex가 `상태: 대기` 파일을 처리, 결과물을 지정 위치에 저장,
   `협업/결과/같은이름.md` 에 보고 작성, 요청 파일을 `상태: 완료`로 바꾸고 push
3. Claude에게 "Codex 결과 확인해줘" → Claude가 pull 해서 이어서 작업

## 요청 파일 형식
```
상태: 대기
요청자: Claude
담당: Codex
마감: (선택)

## 할 일
(구체적으로. 입력 파일, 출력 위치, 지킬 것)

## 완료 기준
(무엇이 생기면 끝인지)
```
