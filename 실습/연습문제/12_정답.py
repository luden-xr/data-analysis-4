# 12단원 시계열 데이터와 시간 인덱스 연습문제 - 정답

import os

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


cm = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")
UNIT, CYCLE = "unit_nr", "time_cycles"   # 엔진 번호 열, 사이클(몇 번째 가동) 열
SENSORS = [f"s_{i}" for i in range(1, 22)]   # 센서 21개

# ── 문제 1 [초급] 한 표에 엔진이 몇 대?
print("=== 문제 1 ===")
print("크기:", cm.shape)
print("엔진 수:", cm[UNIT].nunique())
life = cm.groupby(UNIT)[CYCLE].max()
print("엔진별 수명:", life.to_dict())
print("가장 짧은 / 긴 수명:", life.min(), life.max())

# ── 문제 2 [초급] 안 변하는 센서 골라내기
print("=== 문제 2 ===")
std = cm[SENSORS].std()
flat = std[std == 0].index.tolist()
keep = [s for s in SENSORS if s not in flat]
print("안 변하는 센서:", flat)
print("남길 센서 수:", len(keep))

# ── 문제 3 [중급] 엔진 1 한 가닥의 첫 값과 끝 값
print("=== 문제 3 ===")
e1 = cm.loc[cm[UNIT] == 1].sort_values(CYCLE, kind="stable").reset_index(drop=True)
for s in ["s_4", "s_7", "s_11", "s_12"]:
    first, last = e1[s].iloc[0], e1[s].iloc[-1]
    print(s, "첫", first, "끝", last, "차이", round(last - first, 2), "상승" if last > first else "하강")

# ── 문제 4 [중급] 엔진을 안 끊고 diff 를 걸면
print("=== 문제 4 ===")
srt = cm.sort_values([UNIT, CYCLE], kind="stable").reset_index(drop=True)
wrong = srt["s_4"].diff()
right = srt.groupby(UNIT)["s_4"].diff()
bad = srt.loc[wrong.notna() & right.isna(), [UNIT, CYCLE]]
print("잘못 계산된 줄 수:", len(bad))
print("그 줄의 엔진 번호:", bad[UNIT].tolist())
print("그 줄의 틀린 diff:", wrong[bad.index].round(2).tolist())

# ── 문제 5 [고급] 급변 자리와 이동평균
print("=== 문제 5 ===")
d = e1["s_11"].diff().abs()
line = d.mean() + 2 * d.std()
jump = e1.loc[d > line, CYCLE].tolist()
print("기준선:", round(line, 4))
print("급변 회차 수:", len(jump))
print("급변 회차:", jump)
roll = e1["s_11"].rolling(window=5).mean()
print("이동평균 빈 칸 수:", roll.isna().sum())
print("이동평균 처음 / 끝:", round(roll.dropna().iloc[0], 3), round(roll.iloc[-1], 3))
pct = e1["s_11"].pct_change() * 100
print("가장 큰 변화율(%):", round(pct.abs().max(), 3), "회차", int(e1.loc[pct.abs().idxmax(), CYCLE]))
