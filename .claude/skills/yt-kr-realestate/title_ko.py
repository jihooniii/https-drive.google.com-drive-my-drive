#!/usr/bin/env python3
"""title_ko.py - 한국어 유튜브 제목과 썸네일 문구를 한 쌍으로 점검한다.

yt-package/title.py(MIT, Jake Schincariol)의 방식을 한국어·부동산 영상용으로 옮긴 것.

    python3 title_ko.py --title "..." --thumb "공실 40곳"
    python3 title_ko.py titles.txt --thumb "..."     # 한 줄에 제목 하나, 순위 매김
    python3 title_ko.py --title "..." --json

길이: 원본 기준은 영어 60자(PC 검색)·40자(모바일 홈). 한글은 영문보다 글자 폭이 넓어서, 여기서는
한글 1자 = 폭 1.8, 영문·숫자·공백 1자 = 폭 1로 환산해 같은 기준(60/40)에 댄다. 화면·기기마다
달라지는 추정치이므로, 마지막 확인은 YouTube 스튜디오 미리보기로 한다.
"""
import json, re, sys, os

DESKTOP, MOBILE = 60, 40      # 폭 단위(영문 1자 = 1)
HARD_CHARS = 100              # YouTube 제목 최대 글자 수
HANGUL_W = 1.8

VAGUE = ["대박", "충격", "역대급", "미친", "레전드", "엄청난", "어마어마", "완벽", "최고의", "꿀팁",
         "무조건", "놀라운", "소름", "끝판왕", "난리", "필수"]
# 매물·투자 영상에서 과장·부당 광고로 읽힐 수 있는 표현 (공인중개사법 제18조의2제4항 참고)
RISKY = ["무조건 오르", "무조건 올라", "확실한 수익", "수익 보장", "보장합니다", "100% 수익", "급매 중의 급매",
         "놓치면 후회", "투자 1순위", "무조건 사", "로또"]
FILLER_FRONT = {"오늘", "오늘은", "이번", "이번엔", "드디어", "여러분", "그냥", "진짜", "솔직히"}
JOSA = re.compile(r"(은|는|이|가|을|를|의|에|에서|으로|로|와|과|도|만|까지|부터|보다|이다|입니다|이에요|예요)$")
NUM = re.compile(r"\d[\d,.]*\s?(%|억|만|원|평|㎡|곳|개|명|배|위|층|년|개월|가지|호)?|\d{4}년|\d+월")

def width(t):
    w = 0.0
    for ch in t:
        w += HANGUL_W if re.match(r"[가-힣ㄱ-ㅎㅏ-ㅣ一-龥]", ch) else 1
    return w

def cut_at(t, limit):
    w, out = 0.0, ""
    for ch in t:
        cw = HANGUL_W if re.match(r"[가-힣ㄱ-ㅎㅏ-ㅣ一-龥]", ch) else 1
        if w + cw > limit: break
        w += cw; out += ch
    return out

def stems(t):
    toks = re.findall(r"[가-힣A-Za-z0-9]+", t)
    return {JOSA.sub("", x) for x in toks if len(JOSA.sub("", x)) >= 2}

def check(title, thumb=None):
    t = title.strip()
    n, w = len(t), width(t)
    issues, good = [], []
    if n > HARD_CHARS: issues.append(("길이", f"{n}자 - YouTube 제목 최대 {HARD_CHARS}자를 넘음"))
    elif w > DESKTOP: issues.append(("길이", f"폭 {w:.0f} - PC 검색에서 '{cut_at(t, DESKTOP)}...' 쯤에서 잘릴 수 있음"))
    else: good.append(f"{n}자(폭 {w:.0f}), PC 검색 잘림 기준 안쪽")
    if w > MOBILE:
        issues.append(("모바일", f"모바일 홈에서는 '{cut_at(t, MOBILE)}...' 정도만 보일 수 있음 - 핵심어가 남는지 확인"))
    v = [x for x in VAGUE if x in t]
    if v: issues.append(("흐릿함", f"{', '.join(v)} - 숫자·지명·날짜로 바꾸기"))
    r = [x for x in RISKY if x in t]
    if r: issues.append(("과장광고", f"{', '.join(r)} - 매물·투자 영상이면 부당 표시·광고 소지"))
    nums = [m.group(0) for m in NUM.finditer(t)]
    if nums: good.append(f"구체적인 숫자 있음 ({', '.join(nums[:3])})")
    else: issues.append(("숫자없음", "숫자·날짜·지명이 없음 - 가장 확실한 한 가지 개선"))
    if t.endswith("?"): good.append("질문형 제목")
    first = re.findall(r"[가-힣A-Za-z0-9]+", t)[:1]
    if first and first[0] in FILLER_FRONT:
        issues.append(("앞머리", f"'{first[0]}'로 시작 - 핵심어(지역·업종·숫자)를 앞으로"))
    if thumb:
        shared = stems(t) & stems(thumb)
        if shared:
            issues.append(("중복", f"썸네일이 제목과 같은 말({', '.join(sorted(shared))})을 반복 - 썸네일엔 제목에 없는 말을"))
        else:
            good.append("제목과 썸네일이 서로 다른 말을 함")
        tw = len(thumb.split())
        if tw > 3 or len(re.findall(r"[가-힣]", thumb)) > 10:
            issues.append(("썸네일길이", f"썸네일 {tw}어절 - 피드 크기에서는 3어절·10자 안쪽이 읽힘"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "width": round(w), "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']}자 (폭 {r['width']})   점수 {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<8} {m}")
    for m in r["good"]:      print(f"    ok           {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb) for l in open(a[0], encoding="utf-8").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, ensure_ascii=False, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
