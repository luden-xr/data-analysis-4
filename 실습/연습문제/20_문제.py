# 20단원 분류 평가와 혼동행렬 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 데이터는 엔진 센서 표 1000줄(28_cmapss)입니다

import os

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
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


df = pd.read_csv(dp("28_cmapss_fd001_sample.csv"), encoding="utf-8-sig")   # 센서 6개 + RUL + failure_soon
FEATURES = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]
X = df[FEATURES]            # 문제지
y = df["failure_soon"]      # 정답지 (1 = 고장 임박, RUL 30 이하)

# ── 문제 1 [초급] 설비 6대로 네 칸 세기
# 코드 힌트: accuracy_score, confusion_matrix(...).ravel(), precision_score, recall_score
# 정답 y_true = [1, 0, 1, 1, 0, 0], 예측 y_hat = [1, 0, 0, 1, 1, 0] 인 작은 예로
# 정확도, 혼동행렬을 ravel() 로 편 네 칸(tn, fp, fn, tp), 정밀도, 재현율(소수 4자리)을 출력하세요.
#
# 예상 결과 (출력)
#   정확도: 0.6667
#   tn fp fn tp: 2 1 1 2
#   정밀도: 0.6667
#   재현율: 0.6667
# 힌트: 채점 함수는 모두 (정답, 예측) 순서입니다. ravel() 은 tn, fp, fn, tp 순서로 펼칩니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 정확도와 베이스라인 나란히
# 코드 힌트: train_test_split(X, y, test_size=0.3, random_state=42), RandomForestClassifier(random_state=42).fit, DummyClassifier(strategy="most_frequent"), .score
# X, y 를 학습용 70 · 평가용 30 으로 나누고(random_state=42, stratify 없이), 랜덤 포레스트(random_state=42)를 학습해 평가용을 예측하세요.
# 평가용 줄 수와 그중 고장 임박 수, 숲의 정확도, '많은 쪽만 찍는' 베이스라인 정확도, 둘의 차이(%p, 소수 2자리)를 출력하세요.
# (model, X_test, y_test, y_pred 는 뒤 문제에서 계속 씁니다)
#
# 예상 결과 (출력)
#   평가용: 300 / 고장 임박: 60
#   숲 정확도: 0.87
#   베이스라인 정확도: 0.8
#   차이(%p): 7.0
# 힌트: 베이스라인은 DummyClassifier 를 학습용으로 fit 한 뒤 score(X_test, y_test) 로 잽니다.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 혼동행렬과 정밀도·재현율·F1
# 문제 2 의 y_test, y_pred 로 혼동행렬의 네 칸을 꺼내 TP·FN·FP·TN 을 출력하고,
# 정밀도·재현율·F1 을 네 칸으로 직접 계산해 소수 4자리로 출력하세요(함수 결과와 같아야 합니다).
# 마지막으로 놓친 고장(FN) 설비들의 RUL 중 10 이하인 설비가 몇 대인지 출력하세요.
#
# 예상 결과 (출력)
#   TP 36 FN 24 FP 15 TN 225
#   정밀도: 0.7059 / 함수: 0.7059
#   재현율: 0.6 / 함수: 0.6
#   F1: 0.6486 / 함수: 0.6486
#   놓친 고장 중 RUL 10 이하: 3 대
# 힌트: 정밀도 = TP/(TP+FP), 재현율 = TP/(TP+FN), F1 = 2PR/(P+R). 놓친 줄은 y_test[(y_test == 1) & (y_pred == 0)].index 로 찾아 df 에서 RUL 을 꺼냅니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 임계값 다이얼 돌리기
# model.predict_proba 로 평가용의 고장 확률(1일 확률) proba 를 구하세요(문제 5 에서 다시 씁니다).
# 임계값 0.2·0.3·0.5·0.7 마다 '확률 >= 임계값' 이면 1 로 경보를 만들어 경보 수·재현율·정밀도(소수 3자리)를 한 줄씩 출력하고,
# 확률이 딱 0.5 인 설비 수와 predict() 의 경보 수를 출력하세요.
#
# 예상 결과 (출력)
#   임계값 0.2 경보 117 재현율 0.9 정밀도 0.462
#   임계값 0.3 경보 86 재현율 0.817 정밀도 0.57
#   임계값 0.5 경보 55 재현율 0.65 정밀도 0.709
#   임계값 0.7 경보 27 재현율 0.383 정밀도 0.852
#   확률이 딱 0.5 인 설비: 4
#   predict() 경보: 51
# 힌트: (proba >= t).astype(int) 로 0/1 을 만듭니다. predict() 는 0.5 '초과' 라서 0.5 '이상' 과 경보 수가 다를 수 있어요.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 비용이 고르는 임계값
# 임계값을 0.01 ~ 0.99 (np.arange(1, 100) / 100) 로 옮기며 '확률 >= 임계값' 경보의 FN·FP 를 세고,
# 예상 손실 = 놓침 비용 x FN + 헛경보 비용 x FP (만원) 를 두 가정으로 계산하세요.
#   가정 A: 놓침 500, 헛경보 10      가정 B: 놓침 100, 헛경보 50
# 가정마다 손실이 가장 작은 임계값(같으면 작은 쪽)과 그 손실, 그때 경보 수를 출력하세요.
# 마지막으로 경보가 50건 이하가 되는 첫 임계값과 그때 재현율(소수 3자리)을 출력하세요.
#
# 예상 결과 (출력)
#   가정 A 최적 임계값 0.04 손실 1390 경보 199
#   가정 B 최적 임계값 0.45 손실 2550 경보 63
#   경보 50건 이하 첫 임계값: 0.52 재현율 0.6
# 힌트: 손실을 pd.Series(값, index=grid) 로 모으면 idxmin() 이 가장 작은 첫 임계값을 줍니다.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
