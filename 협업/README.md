# Claude ↔ Codex(ChatGPT) 협업

Claude와 Codex가 이 저장소를 사이에 두고 일을 주고받는 곳입니다. Codex는 ChatGPT 계정으로 로그인되어 있어 **ChatGPT 구독 사용량**으로 일합니다.

## 연결 1 — 직통 (컴퓨터의 Claude가 Codex를 바로 부름)
컴퓨터에서 PowerShell로 **한 번만** 실행:

```
claude mcp add codex -s user -- cmd /c codex mcp-server
```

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
