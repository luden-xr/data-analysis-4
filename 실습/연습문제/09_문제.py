# 09단원 시각화 연습문제 (초급 1~2 · 중급 3~4 · 고급 5)
# 각 TODO 자리에 코드를 채우세요. 그래프는 plt.show() 뒤 plt.close() 합니다.

import os

import matplotlib.pyplot as plt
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

df = pd.read_csv(dp("17_열처리.csv"), encoding="utf-8-sig")  # 열처리 로그
proc = pd.read_csv(dp("17_열처리_공정.csv"), encoding="utf-8-sig")  # 공정 로그 (빈 칸 있음)

# ── 문제 1 [초급] 로트B 온도 선 그래프
# 코드 힌트: df[df['배치'] == '로트B'], plt.figure(figsize=), plt.plot(x, y, marker='o'), title/xlabel/ylabel, plt.xticks(rotation=45), plt.show()
# df 에서 로트B 만 골라 가로축 측정시각, 세로축 온도의 선 그래프를 그리세요.
# 점 표시(marker)·제목·축 이름을 붙이고, 줄 수 / 최저 온도 / 최고 온도를 출력하세요.
#
# 예상 결과 (출력)
#   줄 수: 15
#   최저: 857.6 / 최고: 862.9
# 예상 결과 (그림): 선 1개(점 15개). 가로축 측정시각, 세로축 온도.
# 힌트: 조건 필터로 고른 다음 plt.plot(x, y, marker=...) 순서입니다.
print("=== 문제 1 ===")
# TODO
print("====================실습1====================")


# ── 문제 2 [초급] 배치별 줄 수 막대
# 코드 힌트: df['배치'].value_counts(), plt.bar(count.index, count.values), .to_dict()
# 배치별 줄 수를 세어 막대 그래프로 그리고, 센 결과를 딕셔너리로 출력하세요.
#
# 예상 결과 (출력)
#   {'로트A': 15, '로트B': 15, '로트C': 14}
# 예상 결과 (그림): 막대 3개(로트A·로트B·로트C).
# 힌트: value_counts 로 센 뒤 .index 와 .values 를 plt.bar 에 넘깁니다.
print("=== 문제 2 ===")
# TODO
print("====================실습2====================")


# ── 문제 3 [중급] 배치별 평균 OP값 가로 막대
# 배치별 평균 OP값(소수 2자리)을 작은 것부터 정렬해 가로 막대(barh)로 그리고 출력하세요.
# 막대 옆에는 plt.text 로 값을 적으세요.
#
# 예상 결과 (출력)
#   {'로트C': 69.62, '로트B': 75.84, '로트A': 81.91}
# 예상 결과 (그림): 가로 막대 3개, 막대 끝에 평균값.
# 힌트: groupby → mean → sort_values. text 의 y 위치는 0, 1, 2 입니다.
print("=== 문제 3 ===")
# TODO
print("====================실습3====================")


# ── 문제 4 [중급] 세 배치 온도 겹쳐 그리기
# 세 배치의 온도를 한 그림에 겹쳐 그리세요(색·범례 포함).
# 로트C 는 09:00 측정이 없으니, 시각이 모두 있는 로트A 부터 그리세요.
# 배치별 (줄 수, 첫 시각, 온도 최대-최소 폭)을 출력하세요. 폭은 소수 1자리.
#
# 예상 결과 (출력)
#   로트A | 줄 수 15 | 첫 시각 09:00 | 폭 9.8
#   로트B | 줄 수 15 | 첫 시각 09:00 | 폭 5.3
#   로트C | 줄 수 14 | 첫 시각 09:10 | 폭 8.5
# 예상 결과 (그림): 선 3개와 범례. 로트C 선은 09:10 부터 시작.
# 힌트: 배치 이름 목록을 for 로 돌며 plot(..., label=name) 합니다.
print("=== 문제 4 ===")
# TODO
print("====================실습4====================")


# ── 문제 5 [고급] 2x2 리포트
# plt.subplot 으로 2행 2열 리포트를 만드세요.
# ① 로트A 온도 선 ② 배치별 평균 온도 막대 ③ OP값 히스토그램(bins=10) ④ 온도-CP값 산점도
# 전체 제목(suptitle)을 붙이고, 배치별 평균 온도(소수 2자리)와 온도-CP값 상관(소수 3자리)을 출력하세요.
#
# 예상 결과 (출력)
#   {'로트A': 858.42, '로트B': 859.81, '로트C': 860.42}
#   상관: 0.022
# 예상 결과 (그림): 네 칸짜리 그림 한 장.
# 힌트: plt.subplot(2, 2, 번호) 를 연 뒤 그 칸에 그립니다. 마지막에 tight_layout.
print("=== 문제 5 ===")
# TODO
print("====================실습5====================")
