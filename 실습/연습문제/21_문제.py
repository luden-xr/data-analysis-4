# 21단원 정비 판단과 RUL 통합 분석 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 데이터는 소리 표(29_mimii)·엔진 30대 표(29_cmapss)·스냅샷 30줄입니다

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
# 코드 힌트: IsolationForest(contamination=0.18, random_state=42), .fit, .predict, np.where, value_counts
# 소리 특징 셋(FEATURES)만 X 로 IsolationForest(contamination=0.18, random_state=42)를 학습시켜 줄마다 판정하세요.
# predict 가 준 -1(이상)/1(정상)을 np.where 로 1/0 으로 바꿔 sound["anomaly"] 열을 만들고,
# anomaly 의 0·1 개수, 정답(label)과의 일치율(소수 3자리), 놓침(이상인데 0) 수를 출력하세요.
#
# 예상 결과 (출력)
#   anomaly 개수: {0: 180, 1: 40}
#   일치율: 0.918
#   놓침: 9
# 힌트: label 은 X 에 넣지 않습니다(정답은 채점에만). 일치율은 (sound["anomaly"] == sound["label"]).mean() 입니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 회귀는 빗나간 거리로 채점
# 코드 힌트: mean_absolute_error, mean_squared_error, np.sqrt, r2_score, np.abs
# 실제 RUL actual = [80, 50, 100] 에 대해 두 예측 guess = [78, 60, 95], guess_big = [80, 50, 117] 의
# MAE 와 RMSE(소수 2자리)를 한 줄씩 출력하고, guess 의 r2(소수 3자리)를 출력하세요.
#
# 예상 결과 (출력)
#   guess MAE 5.67 RMSE 6.56
#   guess_big MAE 5.67 RMSE 9.81
#   guess r2: 0.898
# 힌트: RMSE = MSE 의 제곱근입니다. 차이의 합이 같아도 하나가 크게 빗나가면 RMSE 가 뜁니다.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 선형회귀로 남은 수명 맞히기
# 엔진 표의 센서 6개를 X, RUL 을 y 로 학습용 70 · 평가용 30 으로 나누고(random_state=42, 회귀라 stratify 없음)
# LinearRegression 으로 평가용 RUL 을 예측하세요. MAE·RMSE(소수 2자리), r2(소수 3자리),
# 학습용 RUL 평균만 찍었을 때의 MAE(소수 2자리), 과대예측(예측 > 실제)·과소예측 줄 수를 출력하세요.
# (reg, yr_test, rul_pred, mae 는 뒤 문제에서 다시 씁니다)
#
# 예상 결과 (출력)
#   MAE 12.87 RMSE 16.73 r2 0.909
#   평균만 찍은 MAE: 47.18
#   과대예측 781 / 과소예측 845
# 힌트: 평균 찍기는 np.full(len(yr_test), yr_train.mean()) 입니다. 오차 = 예측 - 실제, + 면 과대예측(위험한 쪽)이에요.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 등급 정책과 MAE 여유 점검
# 문제 3 의 rul_pred 에서 음수 예측 수를 세고 np.clip 으로 0 아래를 자른 뒤, pd.cut(BINS, GRADES)로 등급을 매겨
# 등급별 줄 수(GRADES 순서)를 출력하세요. 그리고 |오차| 가 MAE 안에 드는 줄의 비율(%, 소수 1자리)과
# |오차| 의 90 % 를 덮는 여유(np.quantile, 소수 1자리)를 출력하세요.
#
# 예상 결과 (출력)
#   음수 예측: 28 줄
#   등급별 줄 수: {'즉시정비': 271, '계획정비': 263, '정상운영': 1092}
#   MAE 안에 드는 줄(%): 59.6
#   90 % 를 덮는 여유: 28.4
# 힌트: pd.Series(등급).value_counts().reindex(GRADES).to_dict() 로 순서를 고정합니다. 오차는 자르기 전 rul_pred 로 잽니다.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 스냅샷 30대 등급과 누수 점검
# 스냅샷의 unit_id·cycle·RUL·failure_soon 을 정수로 바꾸고, 문제 3 의 reg 로 RUL 을 예측(0 아래는 0)해 등급을 매기세요.
# ① 등급별 엔진 수(GRADES 순서)  ② 즉시정비 엔진 번호(예측 RUL 작은 순)
# ③ 엔진째로 빼고 다시 재기: 엔진을 6대씩 다섯 묶음([1~6], [7~12], ... [25~30])으로 나눠, 묶음마다 나머지 24대의
#    엔진 표 줄로만 LinearRegression 을 학습해 그 6대의 스냅샷을 예측하고(0 아래는 0) 등급을 매깁니다.
#    이렇게 매긴 등급별 엔진 수와, 등급이 ① 과 달라진 엔진 번호를 출력하세요.
# ④ 실제 RUL 이 30 이하인 엔진 중 ③ 의 등급이 즉시정비가 아닌 엔진 번호
#
# 예상 결과 (출력)
#   등급별 엔진 수: {'즉시정비': 7, '계획정비': 13, '정상운영': 10}
#   즉시정비 엔진: [10, 20, 30, 19, 17, 9, 29]
#   엔진째로 뺀 등급별 엔진 수: {'즉시정비': 7, '계획정비': 12, '정상운영': 11}
#   등급이 바뀐 엔진: [25]
#   실제 30 이하인데 즉시정비가 아닌 엔진: [8, 28]
# 힌트: 묶음마다 train_rows = ~engines["unit_id"].isin(묶음), pick = snap["unit_id"].isin(묶음). 예측을 채울 빈 칸은 pd.Series(0.0, index=snap.index).
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
