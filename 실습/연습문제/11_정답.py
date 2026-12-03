# 11단원 종합실습 연습문제 - 정답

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
print("=== 문제 1 ===")
print("크기:", heat.shape)
print("센서 열:", len(sensors))
print("빈 칸:", int(heat.isna().sum().sum()))
print("판정:", heat["판정"].value_counts().to_dict())

# ── 문제 2 [초급] 중복 줄 처리
print("=== 문제 2 ===")
clean = heat.drop_duplicates().reset_index(drop=True)
print("중복:", int(heat.duplicated().sum()))
print("지운 뒤:", len(clean), "줄 / 원본:", len(heat), "줄")

# ── 문제 3 [중급] 빈 칸 많은 센서 가로 막대
print("=== 문제 3 ===")
clean = heat.drop_duplicates().reset_index(drop=True)
rate = (clean[sensors].isna().mean() * 100).sort_values()
rate = rate[rate > 0]
plt.barh(rate.index, rate.values)
plt.axvline(20, color="red", linestyle="--")
plt.title("센서별 빈 칸 비율(%)")
plt.tight_layout()
plt.show()
plt.close()
print(rate[rate > 20].sort_values(ascending=False).round(1).to_dict())

# ── 문제 4 [중급] 열 버리고 중앙값 채우기
print("=== 문제 4 ===")
clean = heat.drop_duplicates().reset_index(drop=True)
drop_cols = [c for c in sensors if clean[c].isna().mean() > 0.2]
filled = clean.drop(columns=drop_cols)
filled_count = int(filled.isna().sum().sum())
for c in sensors:
    if c not in drop_cols:
        filled[c] = filled[c].fillna(filled[c].median())
print("버린 열:", drop_cols)
print("크기:", filled.shape)
print("남은 빈 칸:", int(filled.isna().sum().sum()), "/ 채운 칸:", filled_count)

# ── 문제 5 [고급] IQR 로 sensor_09 채점
print("=== 문제 5 ===")
clean = heat.drop_duplicates().reset_index(drop=True)
s = clean["sensor_09"]
q1, q3 = s.quantile(0.25), s.quantile(0.75)
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
picked = (s < low) | (s > high)
truth = clean["판정"] == 1
hit = int((picked & truth).sum())
plt.hist(s[~truth].dropna(), bins=30, label="정상")
plt.hist(s[truth].dropna(), bins=30, label="이상")
plt.axvline(low, linestyle="--", color="green")
plt.axvline(high, linestyle="--", color="green")
plt.legend()
plt.title("sensor_09 분포")
plt.show()
plt.close()
print("고른 줄", int(picked.sum()), "| 맞춤", hit, "| 놓침", int((~picked & truth).sum()),
      "| 헛맞춤", int((picked & ~truth).sum()))
print("정밀도%", round(hit / int(picked.sum()) * 100, 1), "| 재현율%", round(hit / int(truth.sum()) * 100, 1))
