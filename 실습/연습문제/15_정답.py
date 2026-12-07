# 15단원 상태변화추적과 다중센서 연습문제 - 정답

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


df = pd.read_csv(dp("23_cmapss_fd001_sample.csv"), encoding="utf-8-sig")      # 엔진 5대 사이클 표
ts_raw = pd.read_csv(dp("23_cmapss_unit1_timestamp.csv"), encoding="utf-8-sig")  # 엔진 1 에 시각을 입힌 표
UNIT, CYCLE = "unit_number", "time_cycles"   # 엔진 번호 열, 사이클 열
SENSORS = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]   # 센서 6개

# ── 문제 1 [초급] 엔진 4 고르기 - 안 끊으면 생기는 가짜 변화량
print("=== 문제 1 ===")
print("엔진별 줄 수:", df.groupby(UNIT).size().to_dict())
u4 = df[df[UNIT] == 4].copy().sort_values(CYCLE).reset_index(drop=True)
print("엔진 4:", u4.shape)
border = df.index[df[UNIT] == 4][0]
print("엔진 4 시작 줄:", border)
print("안 끊고 뺀 변화량:", round(df["sensor_2"].diff()[border], 2))
print("엔진 4 안 최대 변화량:", round(u4["sensor_2"].diff().abs().max(), 2))

# ── 문제 2 [초급] 이동평균 창 10 과 손 검산
print("=== 문제 2 ===")
ma10 = u4["sensor_3"].rolling(window=10).mean()
print("NaN 수:", int(ma10.isna().sum()))
print("10번째 값:", round(ma10.iloc[9], 2), "/ 처음 10개 평균:", round(u4["sensor_3"].iloc[:10].mean(), 2))
full = u4["sensor_3"].rolling(10, min_periods=1).mean()
print("min_periods=1 NaN 수:", int(full.isna().sum()), "/ 첫 값:", full.iloc[0])

# ── 문제 3 [중급] 잔차로 변화점 찾기와 두 손잡이
print("=== 문제 3 ===")
s = u4["sensor_3"]
resid = s - s.rolling(10).mean()
thr = 2 * resid.std()
chg = resid.abs() > thr
print("임계값:", round(thr, 3), "/ 변화점:", int(chg.sum()))
print("변화점 사이클:", u4.loc[chg, CYCLE].tolist())


def count_changes(series, window, k):
    r = series - series.rolling(window).mean()
    return int((r.abs() > k * r.std()).sum())


print("창만 바꾸면(배수 2):", {w: count_changes(s, w, 2) for w in (5, 10, 20)})
print("배수만 바꾸면(창 10):", {k: count_changes(s, 10, k) for k in (1.5, 2.0, 3.0)})

# ── 문제 4 [중급] 시간 인덱스로 자르고 하루씩 묶기
print("=== 문제 4 ===")
ts = ts_raw.copy()
ts["timestamp"] = pd.to_datetime(ts["timestamp"])
ts = ts.set_index("timestamp")
print("처음:", ts.index[0], "/ 끝:", ts.index[-1])
print("1월 3일 하루:", len(ts.loc["2024-01-03"]), "줄")
print("1월 2일~4일:", len(ts.loc["2024-01-02":"2024-01-04"]), "줄")
print("sensor_4 하루 평균:", ts["sensor_4"].resample("D").mean().round(1).tolist())
print("6시간 묶음 수:", len(ts["sensor_4"].resample("6h").mean()))

# ── 문제 5 [고급] 정규화로 변화 폭 비교와 상관 강한 쌍
print("=== 문제 5 ===")
n6 = (u4[SENSORS] - u4[SENSORS].min()) / (u4[SENSORS].max() - u4[SENSORS].min())
n6ma = n6.rolling(window=10).mean()
change = n6ma.iloc[150:].mean() - n6ma.iloc[10:40].mean()
for name in change.abs().sort_values(ascending=False).index[:3]:
    print(name, round(change[name], 2))
corr = u4[SENSORS].corr()
pairs = corr.where(~np.eye(len(corr), dtype=bool)).unstack().dropna()
pairs = pairs[pairs.index.map(lambda x: x[0] < x[1])].sort_values()
print("쌍 수:", len(pairs))
print("음의 최강:", pairs.index[0][0], pairs.index[0][1], round(pairs.iloc[0], 3))
print("양의 최강:", pairs.index[-1][0], pairs.index[-1][1], round(pairs.iloc[-1], 3))
a_, b_ = pairs.index[-1]
print("변화량 상관:", round(u4[a_].diff().corr(u4[b_].diff()), 3))
