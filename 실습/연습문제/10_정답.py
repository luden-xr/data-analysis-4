# 10단원 시각화 리포트 연습문제 - 정답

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
print("=== 문제 1 ===")
counts, edges = np.histogram(df["건조출력"], bins=12)
plt.hist(df["건조출력"], bins=12, edgecolor="white")
plt.title("건조출력 분포")
plt.xlabel("건조출력")
plt.ylabel("줄 수")
plt.show()
plt.close()
print("구간별 개수:", counts.tolist())
print("칸 폭:", round(float(edges[1] - edges[0]), 3))

# ── 문제 2 [초급] 세정기 박스플롯
print("=== 문제 2 ===")
plt.boxplot([df["세정기"].values])
plt.xticks([1], ["세정기"])
plt.title("세정기 박스플롯")
plt.show()
plt.close()
q1, q2, q3 = (float(df["세정기"].quantile(q)) for q in (0.25, 0.5, 0.75))
print("Q1", round(q1, 2), "| 중앙값", round(q2, 2), "| Q3", round(q3, 2), "| IQR", round(q3 - q1, 2))

# ── 문제 3 [중급] 제어출력의 박스플롯 한계
print("=== 문제 3 ===")
ctrl = df["제어출력"]
q1, q3 = float(ctrl.quantile(0.25)), float(ctrl.quantile(0.75))
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
inside = ctrl[(ctrl >= lo) & (ctrl <= hi)]
plt.boxplot([ctrl.values])
plt.axhline(lo, linestyle="--", color="red")
plt.axhline(hi, linestyle="--", color="red")
plt.title("제어출력과 IQR 한계")
plt.show()
plt.close()
print("한계:", round(lo, 2), "~", round(hi, 2))
print("한계 밖:", len(ctrl) - len(inside), "줄")
print("수염 끝:", float(inside.min()), "~", float(inside.max()))

# ── 문제 4 [중급] 라인별 건조출력: 평균 막대와 박스플롯
print("=== 문제 4 ===")
stat = df.groupby("라인")["건조출력"].agg(["mean", "median", "std"]).reindex(lines).round(2)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].bar(lines, stat["mean"])
axes[0].set_title("평균")
axes[1].boxplot([df[df["라인"] == n]["건조출력"].values for n in lines])
axes[1].set_xticks([1, 2, 3], lines)
axes[1].set_title("분포")
fig.tight_layout()
plt.show()
plt.close(fig)
print(stat.to_string())

# ── 문제 5 [고급] 상관 히트맵과 가장 센 짝
print("=== 문제 5 ===")
cols = ["소입로온도", "제어출력", "건조출력", "세정기", "CP값"]
corr = df[cols].corr()
fig, ax = plt.subplots(figsize=(7, 6))
image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
fig.colorbar(image)
ax.set_xticks(range(5), cols)
ax.set_yticks(range(5), cols)
pairs = []
for i in range(5):
    for j in range(5):
        ax.text(j, i, str(round(float(corr.iloc[i, j]), 2)), ha="center", va="center")
        if j > i:
            pairs.append((cols[i], cols[j], float(corr.iloc[i, j])))
fig.tight_layout()
plt.show()
plt.close(fig)
pairs.sort(key=lambda p: abs(p[2]), reverse=True)
for a, b, r in pairs[:3]:
    print(a, "-", b, ":", round(r, 3))
