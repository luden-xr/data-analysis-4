# 11단원 종합실습 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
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
# 코드 힌트: df.shape, [c for c in df.columns if c.startswith('sensor_')], df.isna().sum().sum(), value_counts().to_dict()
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
print("====================실습1====================")


# ── 문제 2 [초급] 중복 줄 처리
# 코드 힌트: df.duplicated().sum(), df.drop_duplicates().reset_index(drop=True), len()
# 완전히 같은 줄(두 번째 이후)의 수를 세고, 지운 뒤의 줄 수를 출력하세요. 원본 heat 는 바꾸지 마세요.
#
# 예상 결과 (출력)
#   중복: 2
#   지운 뒤: 300 줄 / 원본: 302 줄
# 예상 결과 (그림): 그림 없음.
# 힌트: duplicated() 와 drop_duplicates().
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 빈 칸 많은 센서 가로 막대
# 중복을 지운 표에서 센서별 빈 칸 비율(%)을 구해, 20% 를 넘는 센서를 큰 순서로 출력하고(소수 1자리)
# 빈 칸이 있는 센서 전체를 barh 로 그리며 20% 위치에 세로선을 넣으세요.
#
# 예상 결과 (출력)
#   {'sensor_12': 40.0, 'sensor_06': 40.0, 'sensor_18': 40.0, 'sensor_11': 25.3, 'sensor_17': 25.0, 'sensor_05': 25.0}
# 예상 결과 (그림): 가로 막대와 빨간 점선.
# 힌트: isna().mean() * 100. 조건 필터 후 sort_values.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 열 버리고 중앙값 채우기
# 중복을 지운 표에서 빈 칸 비율이 20% 를 넘는 센서 열을 버리고, 남은 센서의 빈 칸은 각 열의 중앙값으로 채우세요.
# 버린 열 목록, 처리 후 크기, 남은 빈 칸 수, 채운 칸 수를 출력하세요.
#
# 예상 결과 (출력)
#   버린 열: ['sensor_05', 'sensor_06', 'sensor_11', 'sensor_12', 'sensor_17', 'sensor_18']
#   크기: (300, 16)
#   남은 빈 칸: 0 / 채운 칸: 155
# 예상 결과 (그림): 그림 없음.
# 힌트: drop(columns=...), 그리고 for 로 fillna(median()).
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] IQR 로 sensor_09 채점
# 중복을 지운 표의 sensor_09 에 IQR 1.5배 규칙을 적용해(빈 칸 그대로) 이상치를 고르고
# 판정 == 1 을 정답으로 고른 줄·맞춤·놓침·헛맞춤·정밀도%·재현율% 를 출력하세요(소수 1자리).
# 정상/이상 히스토그램을 겹쳐 그리고 두 경계에 세로선을 넣으세요.
#
# 예상 결과 (출력)
#   고른 줄 33 | 맞춤 20 | 놓침 0 | 헛맞춤 13
#   정밀도% 60.6 | 재현율% 100.0
# 예상 결과 (그림): 두 색 히스토그램과 경계선 2개.
# 힌트: 맞춤 = (picked & truth).sum(). 놓침은 ~picked, 헛맞춤은 ~truth.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
