# 06단원 그룹 집계와 상관관계 - 연습문제 정답

import os
import pandas as pd


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (단원 파일의 dp 와 같은 방식)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "..", "data", name),  # 실습/연습문제 는 data 보다 두 칸 아래
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)

STATE = "냉각기상태"
LOAD = "운전부하"
hyd = pd.read_csv(dp("14_hydraulic.csv"), encoding="utf-8-sig")
qc = pd.read_csv(dp("14_hydraulic_qc.csv"), encoding="utf-8-sig")
std_tbl = pd.read_csv(dp("14_hydraulic_std.csv"), encoding="utf-8-sig")

# ---- 문제 1 [초급] 빈도와 비율
print("[문제 1]")
print(qc["검사결과"].value_counts().to_string())
print((qc["검사결과"].value_counts(normalize=True) * 100).round(1).to_string())

# ---- 문제 2 [초급] 그룹 평균
print("[문제 2]")
print(hyd.groupby(STATE)["온도"].mean().round(2).to_string())

# ---- 문제 3 [초급] 교차표
print("[문제 3]")
print(pd.crosstab(hyd[STATE], hyd["result"], margins=True, margins_name="합계").to_string())

# ---- 문제 4 [중급] 여러 통계를 한 번에
print("[문제 4]")
t = hyd.groupby(STATE)["온도"].agg(["count", "mean", "std", "min", "max"])
print(t.sort_values("mean", ascending=False).round(2).to_string())

# ---- 문제 5 [중급] 구간으로 묶기
print("[문제 5]")
band = pd.cut(hyd["온도"], bins=[30, 40, 50, 60], labels=["낮음", "중간", "높음"])
print(band.value_counts().sort_index().to_string())

# ---- 문제 6 [중급] 두 기준으로 묶기
print("[문제 6]")
print(hyd.pivot_table(index=STATE, columns=LOAD, values="냉각효율", aggfunc="mean").round(2).to_string())
print(hyd.pivot_table(index=STATE, columns=LOAD, values="냉각효율", aggfunc="count").to_string())

# ---- 문제 7 [고급] 그룹 평균과의 차이
print("[문제 7]")
h = hyd.copy()
h["그룹평균"] = h.groupby(STATE)["온도"].transform("mean")
h["편차"] = h["온도"] - h["그룹평균"]
h["절대편차"] = h["편차"].abs()
print(h.nlargest(5, "절대편차")[[STATE, "온도", "그룹평균", "편차"]].round(2).to_string())

# ---- 문제 8 [고급] 전체 상관과 그룹별 상관
print("[문제 8]")
print("%.3f" % hyd["온도"].corr(hyd["냉각효율"]))
for name, g in hyd.groupby(STATE):
    print(name, len(g), "%.3f" % g["온도"].corr(g["냉각효율"]))

# ---- 문제 9 [고급] 요약표에 기준표 붙이기
print("[문제 9]")
h = hyd.copy()
h["고장인가"] = h["result"] == "고장"
s = h.groupby(STATE).agg(사이클수=("온도", "size"), 평균온도=("온도", "mean"),
                         평균효율=("냉각효율", "mean"), 고장판정수=("고장인가", "sum")).reset_index()
s["고장비율%"] = (s["고장판정수"] / s["사이클수"] * 100).round(1)
s = pd.merge(s, std_tbl[[STATE, "담당팀", "위험도"]], on=STATE, how="left")
print(s.sort_values("위험도").round(2).to_string(index=False))
