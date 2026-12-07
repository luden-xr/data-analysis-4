# 21단원 정비 판단과 RUL 통합 분석 연습문제 - 정답

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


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


sound = pd.read_csv(dp("29_mimii_features.csv"))           # 220줄. machine_id · 소리 특징 3개 · label
engines = pd.read_csv(dp("29_cmapss_fd001_sample.csv"))   # 5419줄. 엔진 30대 (unit_id, cycle, 센서 6개, RUL, failure_soon)
snap = pd.read_csv(dp("29_cmapss_snapshot.csv"))          # 30줄. 엔진마다 '지금' 한 줄 (모든 열이 소수로 저장됨)
FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 소리 특징 셋
SENSORS = ["s2", "s3", "s4", "s7", "s11", "s15"]                # 엔진 센서 여섯
GRADES = ["즉시정비", "계획정비", "정상운영"]                     # 등급 이름
BINS = [-np.inf, 30, 60, np.inf]                                # 등급 경계 (30 이하 / 60 이하 / 그 위)

# ── 문제 1 [초급] 정답 없이 이상 판정하기
print("=== 문제 1 ===")
iso = IsolationForest(contamination=0.18, random_state=42)
iso.fit(sound[FEATURES])
raw = iso.predict(sound[FEATURES])
sound["anomaly"] = np.where(raw == -1, 1, 0)
print("anomaly 개수:", sound["anomaly"].value_counts().to_dict())
print("일치율:", round((sound["anomaly"] == sound["label"]).mean(), 3))
print("놓침:", int(((sound["anomaly"] == 0) & (sound["label"] == 1)).sum()))

# ── 문제 2 [초급] 회귀는 빗나간 거리로 채점
print("=== 문제 2 ===")
actual = np.array([80, 50, 100])
guess = np.array([78, 60, 95])
guess_big = np.array([80, 50, 117])
for name, g in (("guess", guess), ("guess_big", guess_big)):
    print(name, "MAE", round(mean_absolute_error(actual, g), 2), "RMSE", round(np.sqrt(mean_squared_error(actual, g)), 2))
print("guess r2:", round(r2_score(actual, guess), 3))

# ── 문제 3 [중급] 선형회귀로 남은 수명 맞히기
print("=== 문제 3 ===")
X = engines[SENSORS]
y_rul = engines["RUL"]
Xr_train, Xr_test, yr_train, yr_test = train_test_split(X, y_rul, test_size=0.3, random_state=42)
reg = LinearRegression().fit(Xr_train, yr_train)
rul_pred = reg.predict(Xr_test)
mae = mean_absolute_error(yr_test, rul_pred)
print("MAE", round(mae, 2), "RMSE", round(np.sqrt(mean_squared_error(yr_test, rul_pred)), 2), "r2", round(r2_score(yr_test, rul_pred), 3))
print("평균만 찍은 MAE:", round(mean_absolute_error(yr_test, np.full(len(yr_test), yr_train.mean())), 2))
err = rul_pred - yr_test.to_numpy()
print("과대예측", int((err > 0).sum()), "/ 과소예측", int((err < 0).sum()))

# ── 문제 4 [중급] 등급 정책과 MAE 여유 점검
print("=== 문제 4 ===")
err = rul_pred - yr_test.to_numpy()
print("음수 예측:", int((rul_pred < 0).sum()), "줄")
grade = pd.cut(np.clip(rul_pred, 0, None), bins=BINS, labels=GRADES)
print("등급별 줄 수:", pd.Series(grade).value_counts().reindex(GRADES).to_dict())
print("MAE 안에 드는 줄(%):", round((np.abs(err) <= mae).mean() * 100, 1))
print("90 % 를 덮는 여유:", round(np.quantile(np.abs(err), 0.9), 1))

# ── 문제 5 [고급] 스냅샷 30대 등급과 누수 점검
print("=== 문제 5 ===")
snap = snap.astype({"unit_id": int, "cycle": int, "RUL": int, "failure_soon": int})
snap_pred = np.clip(reg.predict(snap[SENSORS]), 0, None)
snap["등급"] = pd.cut(snap_pred, bins=BINS, labels=GRADES)
print("등급별 엔진 수:", snap["등급"].value_counts().reindex(GRADES).to_dict())
order = snap.assign(p=snap_pred).sort_values("p", kind="stable")
print("즉시정비 엔진:", order.loc[order["등급"] == "즉시정비", "unit_id"].tolist())
fair = pd.Series(0.0, index=snap.index)
for k in range(5):
    units = list(range(6 * k + 1, 6 * k + 7))
    train_rows = ~engines["unit_id"].isin(units)
    pick = snap["unit_id"].isin(units)
    m = LinearRegression().fit(engines.loc[train_rows, SENSORS], engines.loc[train_rows, "RUL"])
    fair[pick] = m.predict(snap.loc[pick, SENSORS])
fair_grade = pd.cut(fair.clip(lower=0), bins=BINS, labels=GRADES)
print("엔진째로 뺀 등급별 엔진 수:", fair_grade.value_counts().reindex(GRADES).to_dict())
print("등급이 바뀐 엔진:", snap.loc[snap["등급"] != fair_grade, "unit_id"].tolist())
print("실제 30 이하인데 즉시정비가 아닌 엔진:", snap.loc[(snap["RUL"] <= 30) & (fair_grade != "즉시정비"), "unit_id"].tolist())
