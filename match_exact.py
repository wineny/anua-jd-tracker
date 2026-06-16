#!/usr/bin/env python3
"""정확 일치 매칭 테스트
규칙: 맨 앞 [브랜드] 태그들을 모두 제거 → 남은 본문 앞 20자가 정확히 같으면 같은 공고로 본다.
- variant A: 공백 유지하고 앞 20자 비교
- variant B: 공백 제거하고 앞 20자 비교 (띄어쓰기 차이 흡수)
"""
import csv, json, re

def strip_brand(title: str) -> str:
    t = title.strip()
    # 맨 앞에 연속으로 나오는 [ ... ] 태그를 모두 제거
    while True:
        m = re.match(r"\s*\[[^\]]*\]\s*", t)
        if not m:
            break
        t = t[m.end():]
    return t.strip()

def key_a(title: str) -> str:          # 공백 유지
    return strip_brand(title)[:20]

def key_b(title: str) -> str:          # 공백 제거
    return strip_brand(title).replace(" ", "")[:20]

# --- 데이터 로드 ---
wanted = []
with open("wanted_채용공고.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        wanted.append(r["포지션명"])
inner = json.loads(open("/tmp/remember_anua.json", encoding="utf-8").read().strip())
remember = json.loads(inner)["titles"]

for label, keyfn in [("A) 공백 유지", key_a), ("B) 공백 제거", key_b)]:
    rem_keys = {}
    for rt in remember:
        rem_keys.setdefault(keyfn(rt), []).append(rt)
    matched, missing = [], []
    for wt in wanted:
        k = keyfn(wt)
        if k in rem_keys:
            matched.append((wt, rem_keys[k][0]))
        else:
            missing.append(wt)
    print(f"\n========== variant {label} ==========")
    print(f"✅ 정확 일치(같은 공고): {len(matched)}개 / 원티드 {len(wanted)}개")
    print(f"❌ 리멤버에 없음:        {len(missing)}개")
    print("\n  ─ 매칭된 쌍 (앞 20자 일치) ─")
    for wt, rt in matched:
        print(f"   ✓ 원티드: {wt}")
        print(f"     리멤버: {rt}")
    print(f"\n  ─ 리멤버에 없는 것으로 판정된 원티드 공고 {len(missing)}개 ─")
    for wt in missing:
        tag = "  (인턴)" if "인턴" in wt else ""
        print(f"   · {wt}{tag}")
