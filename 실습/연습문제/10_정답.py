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

# ── 문제 3 [초급] 라인별 판정 개수
print("=== 문제 3 ===")
table = df.groupby(["라인", "판정"]).size().unstack(fill_value=0).reindex(lines)
print(table.to_string())

# ── 문제 4 [중급] 제어출력의 박스플롯 한계
print("=== 문제 4 ===")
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

# ── 문제 5 [중급] 라인별 건조출력: 평균 막대와 박스플롯
print("=== 문제 5 ===")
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

# ── 문제 6 [중급] bins 에 따라 달라지는 모양
print("=== 문제 6 ===")
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, b in zip(axes, (5, 15, 40)):
    counts, edges = np.histogram(df["제어출력"], bins=b)
    ax.hist(df["제어출력"], bins=b, edgecolor="white")
    ax.set_title("bins=" + str(b))
    print("bins", b, "| 폭", round(float(edges[1] - edges[0]), 2), "| 최고", int(counts.max()),
          "| 0줄 칸", int((counts == 0).sum()))
fig.tight_layout()
plt.show()
plt.close(fig)

# ── 문제 7 [고급] 상관 히트맵과 가장 센 짝
print("=== 문제 7 ===")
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

# ── 문제 8 [고급] 전체 상관과 판정별 상관
print("=== 문제 8 ===")
print("전체", len(df), "줄:", round(float(df["소입로온도"].corr(df["제어출력"])), 3))
for name, color in [("정상", "tab:blue"), ("이상", "tab:red")]:
    part = df[df["판정"] == name]
    print(name, len(part), "줄:", round(float(part["소입로온도"].corr(part["제어출력"])), 3))
    plt.scatter(part["소입로온도"], part["제어출력"], color=color, label=name, alpha=0.6)
plt.title("온도와 제어출력")
plt.xlabel("소입로온도")
plt.ylabel("제어출력")
plt.legend()
plt.show()
plt.close()

# ── 문제 9 [고급] 2x2 리포트 한 장
print("=== 문제 9 ===")
normal = df[df["판정"] == "정상"]["소입로온도"]
low, high = float(normal.min()), float(normal.max())
rate = ((df["판정"] == "이상").groupby(df["라인"]).mean() * 100).reindex(lines).round(1)
fig, axes = plt.subplots(2, 2, figsize=(12, 9))
axes[0][0].hist(df["소입로온도"], bins=24)
axes[0][0].axvline(low, color="red", linestyle="--")
axes[0][0].axvline(high, color="red", linestyle="--")
axes[0][0].set_title("온도 분포")
axes[0][1].bar(lines, rate.values)
axes[0][1].set_title("라인별 이상 비율(%)")
axes[1][0].boxplot([df[df["라인"] == n]["소입로온도"].values for n in lines])
axes[1][0].set_xticks([1, 2, 3], lines)
axes[1][0].set_title("라인별 온도")
axes[1][1].scatter(df["소입로온도"], df["제어출력"], alpha=0.5)
axes[1][1].set_title("온도와 제어출력")
fig.suptitle("열처리 리포트")
fig.tight_layout()
plt.show()
plt.close(fig)
print("정상 온도 범위:", low, "~", high)
print("범위 밖:", int(((df["소입로온도"] < low) | (df["소입로온도"] > high)).sum()), "줄")
print("라인별 이상 비율:", rate.to_dict())
