# 16단원 시계열 종합 실습 연습문제 - 정답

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


cm = pd.read_csv(dp("24_cmapss_fd001_sample.csv"), encoding="utf-8-sig")            # 엔진 5대, 1042줄 26열
ts = pd.read_csv(dp("24_engine1_timestamp.csv"), encoding="utf-8-sig")              # 엔진 1 + 시각, 192줄
miss = pd.read_csv(dp("24_engine1_timestamp_missing.csv"), encoding="utf-8-sig")    # 위 파일에서 줄·칸을 지운 것
SENSORS = [f"s_{i}" for i in range(1, 22)]                    # 센서 21개
CORE = ["s_2", "s_4", "s_7", "s_11", "s_15", "s_21"]          # 핵심 센서 여섯

# ── 문제 1 [초급] 표 구조와 RUL 한 번 재기
print("=== 문제 1 ===")
print("크기:", cm.shape)
print("엔진별 줄 수:", cm.groupby("unit_nr").size().to_dict())
e1_end = cm.loc[cm["unit_nr"] == 1, "time_cycles"].max()
print("엔진 1 마지막 사이클:", e1_end)
print("100번째 시점의 RUL:", e1_end - 100)

# ── 문제 2 [초급] 엔진 2 를 꺼내고 죽은 센서 빼기
print("=== 문제 2 ===")
e2 = cm[cm["unit_nr"] == 2].reset_index(drop=True)
stds = e2[SENSORS].std()
print("엔진2 행:", len(e2))
print("죽은 센서:", stds[stds <= 0.01].index.tolist())
print("살아있는 센서:", int((stds > 0.01).sum()))

# ── 문제 3 [중급] 시각 인덱스로 묶고, 빠진 시점 채우기
print("=== 문제 3 ===")
ts["timestamp"] = pd.to_datetime(ts["timestamp"])
ts = ts.set_index("timestamp")
print("6시간 집계 행:", len(ts.resample("6h").mean()))
miss["timestamp"] = pd.to_datetime(miss["timestamp"])
miss = miss.set_index("timestamp")
print("채우기 전 빈 칸:", int(miss.isna().sum().sum()), "/ 줄 수:", len(miss))
grid = miss.sort_index().asfreq("1h")
print("격자에 올린 직후 빈 칸:", int(grid.isna().sum().sum()))
print("통째로 빠졌던 줄:", len(grid.index.difference(miss.index)))
clean = grid.interpolate()
print("확정 행:", len(clean), "/ 빈 칸:", int(clean.isna().sum().sum()))

# ── 문제 4 [중급] 엔진 2 s_11 의 이동평균·급변·밴드
print("=== 문제 4 ===")
s = e2["s_11"]
print("창마다 앞의 NaN:", {w: int(s.rolling(w).mean().isna().sum()) for w in (5, 10, 20)})
ma = s.rolling(20).mean()
sd = s.rolling(20).std()
print("ma20 마지막:", round(ma.iloc[-1], 2))
d = s.diff().abs()
thr = d.mean() + 3 * d.std()
jump = d > thr
print("급변 기준:", round(thr, 3), "/ 급변:", int(jump.sum()), "곳 / 사이클:", e2.loc[jump, "time_cycles"].tolist())
over = s > ma + 2 * sd
print("밴드 상단 돌파:", int(over.sum()), "곳 / 사이클:", e2.loc[over, "time_cycles"].tolist())

# ── 문제 5 [고급] 여러 센서의 합의와 앞뒤 절반 대조
print("=== 문제 5 ===")
z = (e2[CORE] - e2[CORE].mean()) / e2[CORE].std()
ef = z.abs() > 2
flag = ef.sum(axis=1)
print("최대 동시 이상:", int(flag.max()))
print("2개 이상 겹친 시점:", int((flag >= 2).sum()), "/ 사이클:", e2.loc[flag >= 2, "time_cycles"].tolist())
half = len(e2) // 2
print("앞 절반 vs 뒤 절반:", int(ef.iloc[:half].sum().sum()), "vs", int(ef.iloc[half:].sum().sum()))
early = ef.iloc[:half].any(axis=1)
print("앞 절반에서 걸린 사이클:", e2.loc[early[early].index, "time_cycles"].tolist())
first2 = int(e2.loc[flag >= 2, "time_cycles"].min())
print("처음 겹친 사이클:", first2, "/ RUL:", int(e2["time_cycles"].max()) - first2)
