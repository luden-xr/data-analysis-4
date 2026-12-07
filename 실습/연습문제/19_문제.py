# 19단원 고장 임박 예측 - RUL 과 랜덤 포레스트 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 데이터는 C-MAPSS 엔진 20대의 사이클 기록입니다

import os

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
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


df = pd.read_csv(dp("27_cmapss_fd001_sample.csv"))   # 엔진 20대 (unit_id, cycle, 센서 6개, RUL)
FEATURES = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]   # 모델에 줄 센서 6개

# ── 문제 1 [초급] 엔진 표 첫인사
# 코드 힌트: df.shape, df["unit_id"].nunique(), df.groupby("unit_id")["cycle"].max(), .min(), .max()
# 표 크기, 엔진 대수, 엔진별 수명(마지막 cycle) 중 가장 짧은·긴 값, 엔진 1 의 수명, RUL 의 최솟값·최댓값을 출력하세요.
# 수명은 엔진마다 cycle 의 최댓값입니다.
#
# 예상 결과 (출력)
#   크기: (3614, 9)
#   엔진 대수: 20
#   가장 짧은 / 긴 수명: 147 215
#   엔진 1 의 수명: 147
#   RUL 범위: 0 214
# 힌트: 엔진 20대가 위아래로 이어 붙은 표입니다. unit_id 로 묶어 cycle 최댓값을 구하면 엔진별 수명이 나옵니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 곧 고장 라벨 만들기
# 코드 힌트: (df["RUL"] <= 30).astype(int), value_counts(), mean(), round()
# RUL 이 30 이하면 1, 아니면 0 인 정답 열 df["failure_soon"] 을 만드세요(이후 문제에서 계속 씁니다).
# 0 과 1 의 개수, 1 의 비율(소수 4자리), '전부 0' 이라고만 답했을 때 맞는 비율(%, 소수 1자리)을 출력하세요.
#
# 예상 결과 (출력)
#   0 개수: 2994 / 1 개수: 620
#   1 비율: 0.1716
#   '전부 0' 점수(%): 82.8
# 힌트: 경계값 30 자신도 1 쪽입니다(이하). 0/1 열의 평균이 곧 1 의 비율이에요.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 임계값을 바꾸면 라벨이 바뀐다
# 임계값 20·30·50 마다 한 줄씩, 1 이 되는 줄 수, 엔진별 1 의 줄 수(서로 다른 값만 리스트로),
# '전부 0' 이라고 답할 때의 정확도(%, 소수 1자리)를 출력하세요.
#
# 예상 결과 (출력)
#   임계값 20 -> 1 이 420 줄 / 엔진마다 [21] / 전부 0 이면 88.4 %
#   임계값 30 -> 1 이 620 줄 / 엔진마다 [31] / 전부 0 이면 82.8 %
#   임계값 50 -> 1 이 1020 줄 / 엔진마다 [51] / 전부 0 이면 71.8 %
# 힌트: for 로 임계값을 돌립니다. 엔진별 줄 수는 df[조건].groupby("unit_id").size().unique().tolist() 로 봅니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 숲을 키우고 공짜 점수와 비교
# X = 센서 6개(FEATURES), y = failure_soon 으로 학습용 80 · 평가용 20 으로 나누세요(random_state=42, stratify=y).
# 나무 100그루 랜덤 포레스트(random_state=42)를 학습해 평가용을 예측하고,
# 학습·평가 줄 수, 숲 정확도(%), '전부 0' 모델(DummyClassifier most_frequent) 정확도(%), 맞춤·놓침·헛맞춤 수를 출력하세요.
# (model, X_test, y_pred 는 문제 5 에서 다시 씁니다)
#
# 예상 결과 (출력)
#   학습 / 평가 줄 수: 2891 723
#   숲 정확도(%): 93.6
#   전부 0 정확도(%): 82.8
#   맞춤 96 놓침 28 헛맞춤 18
# 힌트: 맞춤 = 예측 1·실제 1, 놓침 = 예측 0·실제 1, 헛맞춤 = 예측 1·실제 0. y_test.to_numpy() 와 y_pred 를 & 로 묶어 셉니다.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 중요도와 점검 우선순위 표
# 문제 4 의 model 로 다음을 출력하세요.
# ① 센서 중요도를 큰 순서로 세워 1위·맨 아래 센서 이름, 1위 중요도(소수 3자리)
# ② 평가용에서 곧고장확률(predict_proba 의 1일 확률)이 0.9 이상인 줄 수
# ③ 평가용 줄의 unit_id·cycle·RUL 에 확률을 붙이고, 1 로 예측된 줄만 확률 높은 순(kind="stable")으로 세운 위 5줄의 엔진 번호와 RUL
#
# 예상 결과 (출력)
#   1위 / 맨 아래 센서: sensor_7 sensor_3
#   1위 중요도: 0.287
#   곧고장확률 0.9 이상: 39 줄
#   먼저 볼 5줄의 엔진: [13, 18, 9, 3, 2]
#   그 5줄의 RUL: [5, 11, 14, 6, 0]
# 힌트: df.loc[X_test.index, [...]].reset_index(drop=True) 로 평가용 줄의 정보를 꺼내면 y_pred·확률과 순서가 맞습니다.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
