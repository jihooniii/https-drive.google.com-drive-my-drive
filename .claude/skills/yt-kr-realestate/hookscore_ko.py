#!/usr/bin/env python3
"""hookscore_ko.py - 한국어 유튜브 훅(첫 10~15초 멘트)을 녹화 전에 점검한다.

yt-script/hookscore.py(MIT, Jake Schincariol)의 방식을 한국어·부동산/상권 영상용으로 옮긴 것.
다섯 가지 항목을 0~100으로 매기고, 최종 점수는 평균 60% + 가장 약한 항목 40%.
(네 개가 강해도 하나가 죽으면 거기서 새기 때문에 약한 고리를 크게 본다.)

    python3 hookscore_ko.py hooks.txt            # 한 줄에 훅 하나, 순위 매김
    python3 hookscore_ko.py --hook "한 줄"        # 훅 하나 점수
    python3 hookscore_ko.py --json hooks.txt     # 기계용 출력

한계: 원본은 영어 훅 74개로 보정했지만 이 한국어판은 아직 실제 성과 데이터로 보정하지 않았다.
단어 목록과 길이 기준(SYL_MIN~SYL_MAX)은 추정치다. 낮은 점수는 "다시 볼 이유", 높은 점수는
"잘 될 거라는 약속"이 아니다. 채널 성과가 쌓이면 아래 상수를 고쳐서 맞춘다.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.load(open(os.path.join(HERE, "hooks_ko.json"), encoding="utf-8"))["hooks"]

# 말하는 훅 길이(음절 수). 한국어 낭독을 초당 약 5음절로 잡고 4~11초 분량으로 추정한 값.
SYL_MIN, SYL_MAX = 20, 55

FILLER = ["안녕하세요", "여러분 안녕", "오늘은", "오늘 영상", "구독", "좋아요", "알림 설정", "그냥",
          "진짜로", "약간", "뭐랄까", "일단", "자 그럼", "시작해 볼게요", "시작하겠습니다"]
VAGUE = ["대박", "충격", "역대급", "미친", "레전드", "엄청난", "어마어마", "완벽", "최고의", "꿀팁",
         "무조건", "놀라운", "소름", "핵심 비밀", "비밀", "끝판왕", "필수", "난리"]
CONCRETE = re.compile(
    r"\d[\d,.]*\s?(%|퍼센트|프로|억|천만|만\s?원|만원|원|평|㎡|제곱미터|곳|개|명|가구|세대|배|위|층|"
    r"년|개월|달|주|일|초|분|호|번째|가지)|\d{4}년|\d+월|(두|세|네|다섯) ?배|절반|반토막")
PLACE = re.compile(r"[가-힣]{1,6}(역|동|구|시|로|길|사거리|상권|단지|타워|프라자|빌딩)(?![가-힣])")
YOU = re.compile(r"(여러분|당신|사장님|임차인|임대인|건물주|창업자|자영업자|투자자|세입자|"
                 r"(하시는|하려는|준비 중인|찾는|계신|고민하는|하고 계신) 분)")
STAKE = re.compile(r"(손해|손실|망하|망합|폐업|공실|날리|날려|잃|비용|위험|실패|후회|놓치|떨어|빠지|"
                   r"줄어|하락|전에|절대|함정|속지|사기|분쟁|소송|과태료|벌금|위반)")
CURIOSITY = re.compile(r"(왜|어떻게|무엇|뭘까|어디|얼마|이유|그런데|하지만|근데|정작|아무도|의외|뜻밖|"
                       r"사실은|알고 보니|진짜 이유|까요\??|일까|아닙니다|아니에요|다릅니다|반대|틀렸)")
CLOSED = re.compile(r"(때문입니다|때문이에요|왜냐하면|그래서 결론은|결론부터 말하면)")

def syllables(t): return len(re.findall(r"[가-힣]", t)) + len(re.findall(r"\d+", t)) * 2 + \
                         len(re.findall(r"[A-Za-z]+", t))
def has(t, words): return [w for w in words if w in t]

def specificity(t):
    if not t.strip(): return 0
    nums = len(CONCRETE.findall(t))
    places = len(PLACE.findall(t))
    s = 34 + nums * 22 + min(18, places * 9) - len(has(t, VAGUE)) * 16 - len(has(t, FILLER)) * 6
    return max(0, min(100, s))

def address(t):
    n = len(YOU.findall(t))
    first = 30 if YOU.search(" ".join(t.split()[:6])) else 0
    return max(0, min(100, 26 + n * 20 + first))

def stakes(t):
    n = len(STAKE.findall(t))
    return max(0, min(100, 22 + n * 26 + (14 if CONCRETE.search(t) else 0)))

def curiosity(t):
    n = len(CURIOSITY.findall(t))
    q = 18 if t.strip().endswith("?") else 0
    closed = -18 if CLOSED.search(t) else 0   # 스스로 답해 버린 훅은 궁금증이 남지 않는다
    return max(0, min(100, 24 + n * 17 + q + closed))

def brevity(t):
    n = syllables(t)
    if n == 0: return 0
    if SYL_MIN <= n <= SYL_MAX: return 100
    if n < SYL_MIN: return max(30, 100 - (SYL_MIN - n) * 5)
    return max(10, 100 - (n - SYL_MAX) * 3)

PROPS = [("구체성", specificity), ("시청자 지목", address), ("걸린 것", stakes),
         ("궁금증", curiosity), ("길이", brevity)]
FIX = {
 "구체성": "형용사 하나를 숫자·지명·날짜로 바꾸기 (예: '엄청 늘었다' → '3년 새 40곳 늘었다')",
 "시청자 지목": "첫 여섯 어절 안에 누구에게 하는 말인지 부르기 (예: '분당에서 카페 준비 중인 사장님')",
 "걸린 것": "지금 방식대로 하면 무엇을 잃는지 말하기 (권리금, 공실 기간, 월세)",
 "궁금증": "스스로 답해 버리는 뒷부분을 잘라내기",
 "길이": f"{SYL_MIN}~{SYL_MAX}음절. 소리 내어 읽고 숨이 찰 때 끊기",
}

def classify(t):
    best, hits = None, 0
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, t))
        if n > hits: best, hits = f, n
    return (best["name"] if best else "분류 안 됨"), hits

def score(t):
    parts = {n: fn(t) for n, fn in PROPS}
    vals = list(parts.values())
    verdict = round(0.6 * (sum(vals) / len(vals)) + 0.4 * min(vals))
    name, hits = classify(t)
    return parts, verdict, name, hits

def band(v): return "강함" if v >= 72 else "쓸 만함" if v >= 55 else "약함"

def report(r):
    t = r["hook"]
    print(f"\n  {t}  ({syllables(t)}음절)")
    print(f"  {'-' * 40}")
    for k, v in r["properties"].items():
        print(f"    {k:<8} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'최종':<8} {r['verdict']:3d}  {r['band']}")
    if r["matched"]:
        print(f"    공식     {r['formula']}  (패턴 {r['matched']}개 일치)")
    else:
        print("    공식     분류 안 됨 (공식에 안 맞으면 보통 훅이 아니라 요약이다)")
    low = min(r["properties"], key=r["properties"].get)
    print(f"    약한 곳  {low} - {FIX[low]}")
    v = has(t, VAGUE)
    if v: print(f"    주의     과장어 {', '.join(v)} - 매물 영상이면 과장 광고 소지(legal_checklist.md)")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        lines = [a[a.index("--hook") + 1]]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0], encoding="utf-8").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1 if not a else 0)
    out = []
    for t in lines:
        parts, verdict, name, hits = score(t)
        out.append({"hook": t.strip(), "properties": parts, "verdict": verdict,
                    "band": band(verdict), "formula": name, "matched": hits})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=1)); return
    for r in out: report(r)
    if len(out) > 1:
        print(f"\n  1위: {out[0]['hook']}  ({out[0]['verdict']}, {out[0]['band']})\n")

if __name__ == "__main__":
    main()
