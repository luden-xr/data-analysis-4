# 10단원 시각화 리포트 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 그래프는 plt.show() 뒤 plt.close() 합니다.

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager


def dp(name):
    """data 폴더 안의 파일 경로를 찾아 줍니다 (단원 파일의 dp 에 두 칸 위를 더한 것)"""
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


for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")
lines = ["주간", "야간", "특근"]  # 모든 그림·표는 이 순서

# ── 문제 1 [초급] 건조출력 히스토그램
# 코드 힌트: np.histogram(s, bins=12), plt.hist(s, bins=12, edgecolor='white'), edges[1] - edges[0]
# 건조출력의 히스토그램을 bins=12 로 그리고, np.histogram 으로 구간별 개수와 칸 폭(소수 3자리)을 출력하세요.
#
# 예상 결과 (출력)
#   구간별 개수: [2, 3, 0, 3, 9, 17, 70, 86, 61, 34, 9, 3]
#   칸 폭: 1.508
# 예상 결과 (그림): 건조출력 분포 12칸.
# 힌트: np.histogram 은 (개수, 경계)를 돌려줍니다. 폭 = 경계[1] - 경계[0].
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 세정기 박스플롯
# 코드 힌트: plt.boxplot([s.values]), plt.xticks([1], ['이름']), s.quantile(0.25 / 0.5 / 0.75)
# 세정기 열의 박스플롯을 그리고 Q1, 중앙값, Q3, IQR 을 소수 2자리로 출력하세요.
#
# 예상 결과 (출력)
#   Q1 65.9 | 중앙값 66.7 | Q3 67.8 | IQR 1.9
# 예상 결과 (그림): 상자 1개.
# 힌트: quantile(0.25 / 0.5 / 0.75).
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 제어출력의 박스플롯 한계
# 제어출력의 IQR 아래·위 한계(1.5배, 소수 2자리), 한계 밖 줄 수,
# 실제 수염 끝(한계 안 값의 최소·최대)을 출력하고,
# 박스플롯과 두 한계 가로선(axhline)을 함께 그리세요.
#
# 예상 결과 (출력)
#   한계: 46.65 ~ 116.65
#   한계 밖: 16 줄
#   수염 끝: 49.5 ~ 100.0
# 예상 결과 (그림): 상자 1개, 점선 2개, 상자 아래쪽에 바깥 점.
# 힌트: 수염 끝은 한계 값 자체가 아니라 한계 안에 있는 실제 데이터입니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 라인별 건조출력: 평균 막대와 박스플롯
# plt.subplots(1, 2) 로 왼쪽에 라인별 평균 건조출력 막대(0 부터), 오른쪽에 라인별 박스플롯을 그리세요.
# 라인별 평균·중앙값·표준편차를 소수 2자리 표로 출력하세요.
#
# 예상 결과 (출력)
#        mean  median   std
#   라인
#   주간  21.36    21.8  2.50
#   야간  22.93    23.0  2.16
#   특근  22.19    22.1  2.37
# 예상 결과 (그림): 2칸 그림. 라인 순서 주간·야간·특근.
# 힌트: agg 에 목록을 넘기고 reindex 합니다. 박스플롯에는 값 배열 3개를 목록으로.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 상관 히트맵과 가장 센 짝
# 숫자 열 5개의 상관계수 행렬을 imshow 히트맵(vmin=-1, vmax=1, colorbar)으로 그리고
# 칸마다 값을 적으세요. 서로 다른 열 짝 10개 중 |상관| 이 큰 3개를 출력하세요(소수 3자리).
#
# 예상 결과 (출력)
#   소입로온도 - 제어출력 : -0.736
#   건조출력 - CP값 : -0.095
#   제어출력 - 건조출력 : 0.088
# 예상 결과 (그림): 5x5 색 표.
# 힌트: 이중 for 에서 j > i 인 짝만 모으고 abs 기준으로 정렬합니다.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
