# 17단원 머신러닝 최소 개념과 Z-score 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 데이터는 설비 소리 특징 표(MIMII)와 엔진 한 대의 센서 표(C-MAPSS)입니다

import os

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score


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


sound = pd.read_csv(dp("25_mimii_features.csv"), encoding="utf-8-sig")    # 104줄 · 소리 특징 3개 + label
engine = pd.read_csv(dp("25_cmapss_sample.csv"), encoding="utf-8-sig")    # 40줄 · 엔진 1대의 사이클 기록
FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 소리 표의 피처 세 개
LABEL = "label"              # 소리 표의 라벨(정답) 열. 1 이면 이상
TARGET = "failure_soon"      # 엔진 표의 라벨(정답) 열. 1 이면 고장 임박
THRESHOLD = 3                # Z-score 임계값

# ── 문제 1 [초급] 표 두 개와 라벨 비율
# 코드 힌트: sound.shape, sound[LABEL].value_counts().to_dict(), sound[LABEL].mean(), round()
# 소리 표와 엔진 표 각각의 크기, 라벨 값별 줄 수, 라벨이 1 인 비율(%, 소수 1자리)을 출력하세요.
# 소리 표의 라벨은 LABEL, 엔진 표의 라벨은 TARGET 열입니다.
#
# 예상 결과 (출력)
#   소리 표 크기: (104, 4)
#   소리 표 라벨 값별 줄 수: {0: 96, 1: 8}
#   소리 표 라벨 1 비율: 7.7 %
#   엔진 표 크기: (40, 5)
#   엔진 표 라벨 값별 줄 수: {0: 32, 1: 8}
#   엔진 표 라벨 1 비율: 20.0 %
# 힌트: 0/1 로 된 열의 평균은 '1 의 비율' 입니다. 100 을 곱하면 % 가 됩니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 아무것도 안 배우는 모델의 정확도
# 코드 힌트: DummyClassifier(strategy="most_frequent"), .fit(X, y), .predict(X), accuracy_score(y, 예측)
# 소리 표에서 피처 X = sound[FEATURES], 라벨 y = sound[LABEL] 로 가르세요.
# DummyClassifier(strategy="most_frequent") 를 학습(fit)·예측(predict)해서
# 예측값의 종류, 정확도(%, 소수 1자리), 실제 이상 줄 중 맞힌 줄 수를 출력하세요.
#
# 예상 결과 (출력)
#   예측값의 종류: [0]
#   정확도: 92.3 %
#   이상 중 맞힌 줄: 0
# 힌트: 이 모델은 많은 쪽(0)만 답합니다. 정확도가 높아도 이상은 한 줄도 못 잡습니다 - 정확도의 함정.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 정상 기준 vs 전체 기준
# rms 열로 Z-score 기준을 두 가지로 세웁니다.
# ① 정상 기준: label 이 0 인 줄만으로 평균·표준편차   ② 전체 기준: 104줄 전부로 평균·표준편차
# 두 기준의 평균·표준편차(소수 4자리)를 출력하고, 각 기준으로 |Z| > THRESHOLD 를 이상이라 판정했을 때
# 잡은 줄 수·맞춤(실제 이상을 이상이라 함)·놓침(실제 이상을 정상이라 함)·헛맞춤(실제 정상을 이상이라 함)을 출력하세요.
#
# 예상 결과 (출력)
#   정상 기준 평균 0.1015 표준편차 0.0184
#   정상 기준 잡음 8 맞춤 8 놓침 0 헛맞춤 0
#   전체 기준 평균 0.1322 표준편차 0.1098
#   전체 기준 잡음 6 맞춤 6 놓침 2 헛맞춤 0
# 힌트: Z = (값 - 평균) / 표준편차. 판정에는 라벨을 안 쓰고, 채점에만 씁니다. 기준에 이상이 섞이면 표준편차가 부풀어 이상이 숨습니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] Z-score 열을 만들고 임계값 바꿔 보기
# 정상(label 0) 줄의 rms 평균·표준편차로 104줄 전부의 |Z| 를 계산해 새 열 z_rms 로 붙이세요.
# z_rms 의 최댓값(소수 2자리)을 출력하고, 임계값 2·3·30 마다 잡은 줄·맞춤·놓침·헛맞춤을 한 줄씩 출력하세요.
#
# 예상 결과 (출력)
#   z_rms 최댓값: 28.15
#   임계값 2 잡음 13 맞춤 8 놓침 0 헛맞춤 5
#   임계값 3 잡음 8 맞춤 8 놓침 0 헛맞춤 0
#   임계값 30 잡음 0 맞춤 0 놓침 8 헛맞춤 0
# 힌트: 열 하나를 통째로 빼고 나누면 104줄이 한 번에 계산됩니다. .abs() 로 위·아래 양쪽을 다 봅니다.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 엔진 경보는 몇 사이클 먼저 울리나
# 엔진 표에서 라벨을 안 보고 '앞 20 사이클(cycle <= 20)' 을 정상으로 삼아 sensor_2 의 평균·표준편차(소수 4자리)를 구하세요.
# 40줄 전부의 |Z| 가 THRESHOLD 를 넘으면 경보입니다. 다음을 출력하세요.
# ① 경보가 울린 사이클 목록   ② 처음 울린 사이클과 그때의 RUL
# ③ failure_soon 이 1 로 바뀌는 첫 사이클과, 경보가 그보다 몇 사이클 먼저 울렸는지
# ④ 라벨(failure_soon)로 채점한 맞춤·놓침·헛맞춤
#
# 예상 결과 (출력)
#   기준 평균 642.0175 표준편차 0.3801
#   경보 사이클: [28, 29, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40]
#   첫 경보: 28 / 그때 RUL: 12
#   라벨이 1 로 바뀌는 사이클: 33 / 경보가 5 사이클 먼저
#   맞춤 8 놓침 0 헛맞춤 4
# 힌트: 기준 세우기에는 라벨을 쓰지 않습니다(비지도). 첫 경보의 RUL 은 engine.loc[engine["cycle"] == 첫경보, "RUL"] 로 꺼냅니다.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
