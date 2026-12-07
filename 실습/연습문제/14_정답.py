# 14단원 리샘플링과 시점결측 연습문제 - 정답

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


raw = pd.read_csv(dp("22_열처리.csv"), encoding="utf-8-sig")
STAMP = "timestamp"                  # 측정 시각 열 (읽은 직후에는 글자)
POWER, TEMP = "제어출력", "소입로온도"   # 센서 두 개
SENSORS = [POWER, TEMP]

# ── 문제 1 [초급] 글자 시각을 시간 인덱스로 - 세 단계
print("=== 문제 1 ===")
unsorted = raw.copy()
unsorted[STAMP] = pd.to_datetime(unsorted[STAMP])
unsorted = unsorted.set_index(STAMP)
df = unsorted.sort_index()
print("크기:", df.shape)
print("시간순 - 정렬 전:", unsorted.index.is_monotonic_increasing, "/ 정렬 후:", df.index.is_monotonic_increasing)
print("처음:", df.index.min())
print("끝:", df.index.max())

# ── 문제 2 [초급] 이웃한 두 시각의 간격 세기
print("=== 문제 2 ===")
gaps = df.index.to_series().diff().dt.total_seconds()
print("간격별 개수:", gaps.value_counts().sort_index().to_dict())
print("10초 간격:", int((gaps == 10).sum()), "/", int(gaps.notna().sum()))
print("가장 큰 간격(초):", gaps.max())
end = gaps.idxmax()
print("가장 큰 간격:", end - pd.Timedelta(seconds=gaps.max()), "->", end)

# ── 문제 3 [중급] asfreq 와 resample - 같은 10초, 다른 빈 칸
print("=== 문제 3 ===")
norm = df[SENSORS].asfreq("10s")
rs = df[SENSORS].resample("10s").mean()
print("줄 수 - asfreq:", len(norm), "/ resample:", len(rs))
print("제어출력 빈 칸 - asfreq:", int(norm[POWER].isna().sum()), "/ resample:", int(rs[POWER].isna().sum()))
print("결측 비율(%):", (norm.isna().mean() * 100).round(1).to_dict())
print("같은 자리에서 비었나:", (norm[POWER].isna() == norm[TEMP].isna()).all())
print("버린 원본 기록:", len(df) - int(norm[POWER].notna().sum()))

# ── 문제 4 [중급] 연속 빈 칸 묶음과 채우기 비교
print("=== 문제 4 ===")
isna = norm[POWER].isna()
groups = (isna != isna.shift()).cumsum()
runs = isna.groupby(groups).sum()
runs = runs[runs > 0]
print("연속 결측:", sorted(runs.tolist(), reverse=True))
print("묶음 수:", len(runs), "/ 가장 긴 연속 결측:", int(runs.max()), "칸")
t = "2024-03-01 09:10:30"
print("ffill:", round(norm[POWER].ffill().loc[t], 4), "/ 시간보간:", round(norm[POWER].interpolate(method="time").loc[t], 4))
dropped = norm.dropna()
print("dropna 뒤 줄 수:", len(dropped))
print("dropna 뒤 간격(초):", dropped.index.to_series().diff().dt.total_seconds().value_counts().sort_index().to_dict())

# ── 문제 5 [고급] limit, 주기별 정제, 정비 판단
print("=== 문제 5 ===")
print("limit=2 뒤 남은 빈 칸:", int(norm[POWER].interpolate(limit=2).isna().sum()))
for freq in ["10s", "30s", "1min"]:
    n = df[[POWER]].asfreq(freq)
    c = n[POWER].interpolate(method="time")
    print(freq, "줄수", len(n), "결측", int(n[POWER].isna().sum()), "보간후", int(c.isna().sum()))
clean = norm[POWER].interpolate(method="time")
trend = clean.rolling(window=6, min_periods=1).mean()
final = trend.iloc[-1]
change = trend.iloc[-1] - trend.iloc[0]
status = "정비 검토 필요" if (final > 0.55 or change > 0.1) else ("주의" if change > 0.05 else "정상")
print("최종 추세:", round(final, 3), "/ 변화량:", round(change, 3))
print("판단:", status)
print("추정 비율(%):", round(norm[POWER].isna().mean() * 100, 1))
