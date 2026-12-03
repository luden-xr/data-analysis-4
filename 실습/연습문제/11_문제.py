# 11단원 종합실습 연습문제 (초급 1~3 · 중급 4~6 · 고급 7~9)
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

heat = pd.read_csv(dp("19_열처리_공정.csv"), encoding="utf-8-sig")  # 판정: -1 정상, 1 이상
ai = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")  # 고장여부: 0 정상, 1 고장
sensors = [c for c in heat.columns if c.startswith("sensor_")]

# ── 문제 1 [초급] 처음 보는 표 열기
# heat 의 크기, 센서 열 개수, 전체 빈 칸 수, 판정별 줄 수를 출력하세요.
#
# 예상 결과 (출력)
#   크기: (302, 22)
#   센서 열: 20
#   빈 칸: 746
#   판정: {-1: 282, 1: 20}
# 예상 결과 (그림): 그림 없음.
# 힌트: shape, len, isna().sum().sum(), value_counts().
print("=== 문제 1 ===")
# TODO


# ── 문제 2 [초급] 중복 줄 처리
# 완전히 같은 줄(두 번째 이후)의 수를 세고, 지운 뒤의 줄 수를 출력하세요. 원본 heat 는 바꾸지 마세요.
#
# 예상 결과 (출력)
#   중복: 2
#   지운 뒤: 300 줄 / 원본: 302 줄
# 예상 결과 (그림): 그림 없음.
# 힌트: duplicated() 와 drop_duplicates().
print("=== 문제 2 ===")
# TODO


# ── 문제 3 [초급] 제품타입 개수와 고장 비율
# ai 에서 제품타입별 줄 수와 고장 비율(%, 소수 2자리)을 출력하세요.
#
# 예상 결과 (출력)
#   줄 수: {'L': 410, 'M': 229, 'H': 161}
#   고장 비율%: {'H': 7.45, 'L': 5.37, 'M': 6.11}
# 예상 결과 (그림): 그림 없음.
# 힌트: 0·1 열의 평균은 곧 비율입니다.
print("=== 문제 3 ===")
# TODO


# ── 문제 4 [중급] 빈 칸 많은 센서 가로 막대
# 중복을 지운 표에서 센서별 빈 칸 비율(%)을 구해, 20% 를 넘는 센서를 큰 순서로 출력하고(소수 1자리)
# 빈 칸이 있는 센서 전체를 barh 로 그리며 20% 위치에 세로선을 넣으세요.
#
# 예상 결과 (출력)
#   {'sensor_12': 40.0, 'sensor_06': 40.0, 'sensor_18': 40.0, 'sensor_11': 25.3, 'sensor_17': 25.0, 'sensor_05': 25.0}
# 예상 결과 (그림): 가로 막대와 빨간 점선.
# 힌트: isna().mean() * 100. 조건 필터 후 sort_values.
print("=== 문제 4 ===")
# TODO


# ── 문제 5 [중급] 열 버리고 중앙값 채우기
# 중복을 지운 표에서 빈 칸 비율이 20% 를 넘는 센서 열을 버리고, 남은 센서의 빈 칸은 각 열의 중앙값으로 채우세요.
# 버린 열 목록, 처리 후 크기, 남은 빈 칸 수, 채운 칸 수를 출력하세요.
#
# 예상 결과 (출력)
#   버린 열: ['sensor_05', 'sensor_06', 'sensor_11', 'sensor_12', 'sensor_17', 'sensor_18']
#   크기: (300, 16)
#   남은 빈 칸: 0 / 채운 칸: 155
# 예상 결과 (그림): 그림 없음.
# 힌트: drop(columns=...), 그리고 for 로 fillna(median()).
print("=== 문제 5 ===")
# TODO


# ── 문제 6 [중급] 공구마모 구간별 고장률
# ai 의 공구마모_min 을 0~50~100~150~200~300 구간으로 나눠(0 포함) 구간별 줄 수·고장 수·고장률(%, 2자리)을 출력하고
# 고장률 막대를 그리세요.
#
# 예상 결과 (출력)
#                   count  sum   mean
#   공구마모_min
#   (-0.001, 50.0]    142    1   0.70
#   (50.0, 100.0]     158    2   1.27
#   (100.0, 150.0]    176    3   1.70
#   (150.0, 200.0]    156   18  11.54
#   (200.0, 300.0]    168   24  14.29
# 예상 결과 (그림): 막대 5개.
# 힌트: pd.cut(..., include_lowest=True) 뒤 groupby(observed=True).agg.
print("=== 문제 6 ===")
# TODO


# ── 문제 7 [고급] IQR 로 sensor_09 채점
# 중복을 지운 표의 sensor_09 에 IQR 1.5배 규칙을 적용해(빈 칸 그대로) 이상치를 고르고
# 판정 == 1 을 정답으로 고른 줄·맞춤·놓침·헛맞춤·정밀도%·재현율% 를 출력하세요(소수 1자리).
# 정상/이상 히스토그램을 겹쳐 그리고 두 경계에 세로선을 넣으세요.
#
# 예상 결과 (출력)
#   고른 줄 33 | 맞춤 20 | 놓침 0 | 헛맞춤 13
#   정밀도% 60.6 | 재현율% 100.0
# 예상 결과 (그림): 두 색 히스토그램과 경계선 2개.
# 힌트: 맞춤 = (picked & truth).sum(). 놓침은 ~picked, 헛맞춤은 ~truth.
print("=== 문제 7 ===")
# TODO


# ── 문제 8 [고급] 파생 열 만들어 겨루기
# ai 에 온도차_K(공정온도 - 공기온도)와 출력지표(회전속도 x 토크) 열을 만드세요.
# 토크_Nm, 공구마모_min, 온도차_K, 출력지표 각각에 대해 '값이 큰 상위 5%(0.95 분위수 초과)' 를 고장으로 찍었을 때
# 고른 줄·맞춤·정밀도%(1자리)를 표로 만들어 정밀도 큰 순서로 출력하세요.
#
# 예상 결과 (출력)
#             고른줄  맞춤  정밀도%
#   열
#   토크_Nm      40   5  12.5
#   공구마모_min   40   4  10.0
#   온도차_K      39   3   7.7
#   출력지표       40   3   7.5
# 예상 결과 (그림): 그림 없음. 4행 표.
# 힌트: for 로 열마다 딕셔너리를 모아 DataFrame → set_index → sort_values.
print("=== 문제 8 ===")
# TODO


# ── 문제 9 [고급] 우연의 크기 재기
# 중복을 지운 표에서 sensor_09 의 IQR 이상치가 판정 1 을 맞춘 수를 '진짜 맞춤' 이라 합니다.
# np.random.default_rng(0) 로 판정을 200번 섞고, 매번 센서 20개 중 '가장 많이 맞춘 수' 를 기록하세요.
# 진짜 맞춤, 우연 1등의 평균(2자리)·최대, 우연이 진짜 이상이었던 횟수를 출력하고
# 우연 1등 히스토그램에 진짜 맞춤 세로선을 그리세요.
#
# 예상 결과 (출력)
#   진짜 맞춤: 20
#   우연 1등 평균: 3.17 | 최대: 6
#   우연이 진짜 이상인 횟수: 0 / 200
# 예상 결과 (그림): 히스토그램 1개와 세로선.
# 힌트: 이상치 참거짓 목록은 반복문 밖에서 한 번만 만들고, rng.permutation 으로 정답만 섞습니다.
print("=== 문제 9 ===")
# TODO
