#!/usr/bin/env python3
"""채용공고 크로스플랫폼 매칭 테스트 (프로토타입)
- 원티드: CSV (기준 목록)
- 리멤버: agent-browser 스크랩 결과 (JSON)
- 목적: 원티드 포지션이 리멤버에도 올라가 있는지 매칭 → 빠진 곳 탐지
"""
import csv, json, re, sys
from difflib import SequenceMatcher

BRANDS = ["아누아", "anua", "アヌア", "더파운더즈", "the founders", "프롬랩스", "fromlabs",
          "프로젝트21", "project21", "인턴", "전환형", "채용연계형", "단기"]

# 직급/공통 잡음어: 매칭 신호가 약해 토큰에서 제외
STOP = {"매니저","매니져","담당자","리드","lead","specialist","sr","senior","시니어",
        "팀장급","파트","파트리더","님","및","the","of","and","글로벌","global"}

def tokens(title: str) -> set:
    t = title.lower()
    t = re.sub(r"\[[^\]]*\]", " ", t)          # [브래킷] 제거
    t = re.sub(r"\([^)]*\)", " ", t)            # (괄호) 제거
    for b in BRANDS:
        t = t.replace(b.lower(), " ")
    t = re.sub(r"[^0-9a-z가-힣]+", " ", t)        # 특수문자 제거
    toks = {w for w in t.split() if len(w) >= 2 and w not in STOP}
    return toks

def normalize(title: str):
    return tokens(title)

def sim(a: set, b: set) -> float:
    # 토큰 자카드(겹치는 단어 비율) — 어순이 달라도 견고
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / min(len(a), len(b))   # 짧은 쪽 기준 포함도

# --- 원티드 로드 ---
wanted = []
with open("wanted_채용공고.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        wanted.append({"title": r["포지션명"], "norm": normalize(r["포지션명"])})

# --- 리멤버 로드 (eval JSON 디코드) ---
# 파일 내용은 JSON 문자열 리터럴("...{...}...") → 이중 json.loads 로 안전 디코드
raw = open("/tmp/remember_anua.json", encoding="utf-8").read().strip()
inner = json.loads(raw)            # 외부 따옴표/\" 해제 → 내부 JSON 텍스트
remember_titles = json.loads(inner)["titles"]
remember = [{"title": t, "norm": normalize(t)} for t in remember_titles]

# --- 매칭: 원티드 각 포지션 → 리멤버 최고 유사도 ---
THRESHOLD = 0.6
matched, missing = [], []
used = set()
for w in wanted:
    best, best_score = None, 0.0
    for i, rm in enumerate(remember):
        s = sim(w["norm"], rm["norm"])
        if s > best_score:
            best, best_score, best_i = rm, s, i
    if best_score >= THRESHOLD:
        matched.append((w["title"], best["title"], round(best_score, 2)))
        used.add(best_i)
    else:
        missing.append((w["title"], best["title"] if best else "-", round(best_score, 2)))

remember_only = [remember[i]["title"] for i in range(len(remember)) if i not in used]

print(f"=== 원티드 {len(wanted)}개 / 리멤버 {len(remember)}개 ===\n")
print(f"✅ 양쪽 다 있음(매칭): {len(matched)}개")
print(f"❌ 원티드엔 있는데 리멤버에서 못 찾음: {len(missing)}개\n")
print("───── ❌ 리멤버에 빠진 것으로 보이는 원티드 공고 ─────")
for w, r, s in missing:
    print(f"  · {w}   (최고유사 {s})")
print(f"\n───── ℹ️ 리멤버에만 있고 원티드와 매칭 안 된 것: {len(remember_only)}개 ─────")
for t in remember_only:
    print(f"  · {t}")
