# 09단원 시각화 연습문제 - 정답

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
print("=== 문제 1 ===")
lot_b = df[df["배치"] == "로트B"]
plt.figure(figsize=(10, 4))
plt.plot(lot_b["측정시각"], lot_b["온도"], marker="o")
plt.title("로트B 온도 흐름")
plt.xlabel("측정시각")
plt.ylabel("온도")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
plt.close()
print("줄 수:", len(lot_b))
print("최저:", float(lot_b["온도"].min()), "/ 최고:", float(lot_b["온도"].max()))

# ── 문제 2 [초급] 배치별 줄 수 막대
print("=== 문제 2 ===")
count = df["배치"].value_counts()
plt.bar(count.index, count.values)
plt.title("배치별 측정 줄 수")
plt.xlabel("배치")
plt.ylabel("줄 수")
plt.show()
plt.close()
print(count.to_dict())

# ── 문제 3 [초급] 온도 히스토그램
print("=== 문제 3 ===")
counts, edges, _ = plt.hist(df["온도"], bins=7, edgecolor="white")
plt.title("온도 분포")
plt.xlabel("온도")
plt.ylabel("줄 수")
plt.show()
plt.close()
print("구간별 개수:", counts.astype(int).tolist())
print("합이 전체 줄 수와 같은가:", int(counts.sum()) == len(df))

# ── 문제 4 [중급] 배치별 평균 OP값 가로 막대
print("=== 문제 4 ===")
op_mean = df.groupby("배치")["OP값"].mean().round(2).sort_values()
plt.barh(op_mean.index, op_mean.values)
for i in range(len(op_mean)):
    plt.text(op_mean.values[i], i, str(op_mean.values[i]))
plt.title("배치별 평균 OP값")
plt.xlabel("평균 OP값")
plt.show()
plt.close()
print(op_mean.to_dict())

# ── 문제 5 [중급] 세 배치 온도 겹쳐 그리기
print("=== 문제 5 ===")
plt.figure(figsize=(10, 4))
for name, color in [("로트A", "tab:blue"), ("로트B", "tab:orange"), ("로트C", "tab:green")]:
    part = df[df["배치"] == name]
    plt.plot(part["측정시각"], part["온도"], color=color, label=name)
    width = round(float(part["온도"].max() - part["온도"].min()), 1)
    print(name, "| 줄 수", len(part), "| 첫 시각", part["측정시각"].tolist()[0], "| 폭", width)
plt.title("배치별 온도")
plt.xlabel("측정시각")
plt.ylabel("온도")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.show()
plt.close()

# ── 문제 6 [중급] 온도와 OP값 산점도 + 기준선
print("=== 문제 6 ===")
plt.scatter(df["온도"], df["OP값"])
plt.axhline(90, color="red", linestyle="--", label="OP 90")
plt.title("온도와 OP값")
plt.xlabel("온도")
plt.ylabel("OP값")
plt.legend()
plt.show()
plt.close()
print("OP 90 이상:", int((df["OP값"] >= 90).sum()), "줄")
print("상관계수:", round(float(df["온도"].corr(df["OP값"])), 3))

# ── 문제 7 [고급] 2x2 리포트
print("=== 문제 7 ===")
lot_a = df[df["배치"] == "로트A"]
temp_mean = df.groupby("배치")["온도"].mean().round(2)
plt.figure(figsize=(12, 8))
plt.subplot(2, 2, 1)
plt.plot(lot_a["측정시각"], lot_a["온도"])
plt.xticks(rotation=90)
plt.title("로트A 온도")
plt.subplot(2, 2, 2)
plt.bar(temp_mean.index, temp_mean.values)
plt.title("배치별 평균 온도")
plt.subplot(2, 2, 3)
plt.hist(df["OP값"], bins=10)
plt.title("OP값 분포")
plt.subplot(2, 2, 4)
plt.scatter(df["온도"], df["CP값"])
plt.title("온도와 CP값")
plt.suptitle("열처리 로그 리포트")
plt.tight_layout()
plt.show()
plt.close()
print(temp_mean.to_dict())
print("상관:", round(float(df["온도"].corr(df["CP값"])), 3))

# ── 문제 8 [고급] 빈 칸 처리 전후 비교
print("=== 문제 8 ===")
before = proc["OP값"].dropna()
after = proc["OP값"].fillna(proc["OP값"].mean())
plt.figure(figsize=(11, 4))
for pos, label, data in [(1, "버림", before), (2, "평균 채움", after)]:
    plt.subplot(1, 2, pos)
    plt.hist(data, bins=10, edgecolor="white")
    plt.title(label)
    plt.xlabel("OP값")
    print(label, "| 줄 수", len(data), "| 평균", round(float(data.mean()), 2),
          "| 표준편차", round(float(data.std()), 2))
plt.tight_layout()
plt.show()
plt.close()

# ── 문제 9 [고급] 이상 판정을 색으로 찾기
print("=== 문제 9 ===")
color_map = proc["result"].map({"정상": "tab:blue", "이상": "tab:red"})
plt.scatter(proc["OP값"], proc["소입로온도1존"], c=color_map)
plt.axhline(855, linestyle="--", color="gray")
plt.axhline(865, linestyle="--", color="gray")
plt.title("OP값과 온도 (빨강 = 이상)")
plt.xlabel("OP값")
plt.ylabel("소입로온도1존")
plt.show()
plt.close()
outside = proc[(proc["소입로온도1존"] < 855) | (proc["소입로온도1존"] > 865)]
print("범위 밖:", len(outside), "줄")
print("범위 밖의 result:", outside["result"].value_counts().to_dict())
print("라인별 이상:", proc[proc["result"] == "이상"]["라인"].value_counts().to_dict())
