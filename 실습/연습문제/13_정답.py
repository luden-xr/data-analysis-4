# 13단원 추세와 변동성과 주기 연습문제 - 정답

import os

import numpy as np
import pandas as pd

def dp(name):
    """data 폴더 안의 파일 경로를 찾아 줍니다 (단원 파일의 dp 에 한 칸 위를 더한 것)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
        os.path.join(here, "..", "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


cm = pd.read_csv(dp("21_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
UNIT, CYCLE = "unit_nr", "time_cycles"   # 엔진 번호 열, 작동 회차 열
SENSORS = ["s_2", "s_3", "s_4", "s_7", "s_11"]   # 이 단원에서 보는 센서 5개

# ── 문제 1 [초급] 엔진 3 한 가닥 꺼내기
print("=== 문제 1 ===")
print("크기:", cm.shape)
print("엔진별 줄 수:", cm.groupby(UNIT).size().to_dict())
e3 = cm.loc[cm[UNIT] == 3].sort_values(CYCLE, kind="stable").reset_index(drop=True)
print("엔진 3 줄 수:", len(e3))
print("회차 범위:", e3[CYCLE].iloc[0], "~", e3[CYCLE].iloc[-1])
print("오름차순인가:", e3[CYCLE].is_monotonic_increasing)

# ── 문제 2 [초급] 창 20 이동평균으로 추세 판정
print("=== 문제 2 ===")
ma20 = e3["s_3"].rolling(window=20).mean()
first, last = ma20.dropna().iloc[0], ma20.iloc[-1]
print("NaN 수:", int(ma20.isna().sum()))
print("ma20 첫 / 끝:", round(first, 4), round(last, 4))
print("차이:", round(last - first, 4))
print("판정:", "상승" if last > first else "하강")

# ── 문제 3 [중급] 이동표준편차 사분기 비와 흔들림 판정
print("=== 문제 3 ===")
for c in SENSORS:
    qv = np.array_split(e3[c].rolling(20).std().dropna().values, 4)
    qd = np.array_split(e3[c].diff().rolling(20).std().dropna().values, 4)
    a_ = qv[3].mean() / qv[0].mean()
    b_ = qd[3].mean() / qd[0].mean()
    if a_ > 1.2 and b_ > 1.2:
        verdict = "흔들림이 커졌다"
    elif a_ > 1.2:
        verdict = "추세가 급해졌다"
    else:
        verdict = "변동성 변화 없음"
    print(c, round(float(a_), 2), round(float(b_), 2), verdict)

# ── 문제 4 [중급] 원본 상관과 변화량 상관
print("=== 문제 4 ===")
corr = e3[SENSORS].corr()
dcorr = e3[SENSORS].diff().corr()
pairs = []
for i in range(len(SENSORS)):
    for j in range(i + 1, len(SENSORS)):
        pairs.append((SENSORS[i], SENSORS[j], corr.iloc[i, j], dcorr.iloc[i, j]))
pairs.sort(key=lambda x: -abs(x[2]))
for a_, b_, v0, v1 in pairs[:3]:
    print(a_, b_, round(v0, 4), round(v1, 4))
print("강한 쌍 수 - 원본:", sum(abs(p[2]) >= 0.7 for p in pairs), "/ 변화량:", sum(abs(p[3]) >= 0.7 for p in pairs))

# ── 문제 5 [고급] 엔진 5대 s_11 변화점
print("=== 문제 5 ===")
found = 0
for u in sorted(cm[UNIT].unique()):
    e = cm.loc[cm[UNIT] == u].sort_values(CYCLE, kind="stable").reset_index(drop=True)
    r = e["s_11"].rolling(20).std()
    base = r.dropna().iloc[:50].mean()
    over = e[CYCLE][r > base * 2]
    if len(over):
        cp = int(over.iloc[0])
        left = int(e[CYCLE].max()) - cp + 1
        found += 1
        print("엔진", u, "수명", len(e), "평소", round(base, 4), "변화점", cp, "남은", left, round(left / len(e) * 100, 1), "%")
    else:
        print("엔진", u, "수명", len(e), "평소", round(base, 4), "변화점 없음")
print("변화점이 있는 엔진 수:", found)
