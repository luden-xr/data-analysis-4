# 18단원 이상탐지 해석과 IsolationForest 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 데이터는 설비 소리 특징 220줄(MIMII, label 있음)과 label 이 없는 새 측정 40줄입니다

import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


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


df = pd.read_csv(dp("26_mimii_features.csv"), encoding="utf-8-sig")    # 220줄 · 특징 3개 + label
new = pd.read_csv(dp("26_mimii_new.csv"), encoding="utf-8-sig")        # 40줄 · label 없는 새 측정
FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 세기 · 톤 · 거칠기
LABEL = "label"          # 정답 열 (1 = 이상). 정상 줄 고르기와 채점에만 씁니다
SEED = 42                # 무작위 고정값

# ── 문제 1 [초급] 표를 열고 정답 분포 보기
# 코드 힌트: df.shape, df[LABEL].value_counts().to_dict(), (df[LABEL] == 0).mean(), round()
# 표의 크기와 label 값별 줄 수를 출력하세요.
# 그리고 전부 '정상' 이라고만 찍었을 때의 정확도(%, 소수 1자리)를 출력하세요.
#
# 예상 결과 (출력)
#   크기: (220, 4)
#   label 분포: {0: 180, 1: 40}
#   전부 정상이라 찍은 정확도: 81.8 %
# 힌트: 정상 줄의 비율이 곧 '아무것도 안 하는 판정' 의 정확도입니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 정상 데이터로 기준선 세우기
# 코드 힌트: df[df[LABEL] == 0], normal[f].mean(), normal[f].std(), round(값, 3)
# label 이 0 인 정상 줄만 모은 표 normal 을 만드세요(normal 은 문제 3·4 에서 다시 씁니다).
# 정상 줄 수를 출력하고, 세 특징마다 정상 평균과 정상 표준편차(소수 3자리), 그리고
# 전체 220줄의 표준편차가 정상 표준편차의 몇 배인지(소수 2자리)를 한 줄씩 출력하세요.
#
# 예상 결과 (출력)
#   정상 개수: 180
#   rms 0.05 0.012 전체/정상 표준편차: 2.08 배
#   spectral_centroid 1979.099 239.176 전체/정상 표준편차: 1.37 배
#   zero_crossing_rate 0.091 0.019 전체/정상 표준편차: 1.24 배
# 힌트: 기준선은 정상만으로 세웁니다. 이상이 섞이면 표준편차가 부풀어 이상이 숨습니다.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] rms 의 Z-score 와 임계값 2·3
# 정상 기준(normal 의 rms 평균·표준편차)으로 220줄 전부의 rms Z-score 를 새 열 z_rms 로 만드세요(부호 그대로).
# 가장 튄 줄의 번호(z_rms 가 가장 큰 줄)와 Z 의 최솟값·최댓값(소수 2자리)을 출력하고,
# 임계값 2·3 마다 |Z| 가 그 값을 넘는 줄 수·맞춤·놓침·헛맞춤을 출력하세요. (z_rms 는 문제 4 에서 다시 씁니다)
#
# 예상 결과 (출력)
#   가장 튄 줄: 70 / Z 범위: -2.91 ~ 9.01
#   임계값 2 잡음 36 맞춤 26 놓침 14 헛맞춤 10
#   임계값 3 잡음 23 맞춤 23 놓침 17 헛맞춤 0
# 힌트: 판정은 절댓값 |Z| 로 합니다. 채점의 정답은 df[LABEL] == 1 입니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 세 특징 종합 판정
# 세 특징 각각을 정상 기준으로 Z-score 로 바꿔, 특징마다 |Z| > 3 인 줄 수를 출력하세요.
# 세 특징 중 하나라도 |Z| > 3 이면 '종합 이상' 입니다. 종합 이상 줄 수와 맞춤·놓침·헛맞춤을 출력하세요.
# 마지막으로 문제 3 의 rms 하나(|z_rms| > 3)가 놓친 이상 수와 비교해 출력하세요.
#
# 예상 결과 (출력)
#   rms |Z| > 3 : 23 줄
#   spectral_centroid |Z| > 3 : 16 줄
#   zero_crossing_rate |Z| > 3 : 5 줄
#   종합 이상: 39 맞춤 37 놓침 3 헛맞춤 2
#   rms 하나가 놓친 이상: 17
# 힌트: 참거짓 줄은 | (또는) 로 합칩니다. 처음에는 pd.Series(False, index=df.index) 로 시작하면 편합니다.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] IsolationForest 로 점검 목록 만들기
# label 을 빼고 특징 세 개만으로 IsolationForest(contamination=0.18, random_state=SEED) 를 학습(fit)하세요.
# ① predict 결과에 든 값의 종류와, -1(이상)을 1 로·1(정상)을 0 으로 바꾼 이상 개수를 출력하세요.
# ② label 로 채점한 맞춤·놓침·헛맞춤을 출력하세요.
# ③ score_samples 점수가 가장 작은(가장 이상한) 10줄 중 실제 이상(label 1) 수와, 1순위 줄 번호를 출력하세요.
# ④ 학습한 모델을 새 데이터 new 에 그대로 적용해 이상으로 잡힌 개수를 출력하세요.
#
# 예상 결과 (출력)
#   pred 에 든 값: [-1, 1]
#   이상 개수: 40
#   맞춤 26 놓침 14 헛맞춤 14
#   Top 10 중 실제 이상: 9 / 1순위 줄: 70
#   새 데이터 이상: 8 / 40
# 힌트: predict 는 -1 이 이상, 1 이 정상입니다(거꾸로 바꾸는 실수 주의). 점수는 작을수록 이상합니다. 새 데이터에는 fit 을 다시 하지 않습니다.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
