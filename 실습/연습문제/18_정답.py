# 18단원 이상탐지 해석과 IsolationForest 연습문제 - 정답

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
print("=== 문제 1 ===")
print("크기:", df.shape)
print("label 분포:", df[LABEL].value_counts().to_dict())
print("전부 정상이라 찍은 정확도:", round((df[LABEL] == 0).mean() * 100, 1), "%")

# ── 문제 2 [초급] 정상 데이터로 기준선 세우기
print("=== 문제 2 ===")
normal = df[df[LABEL] == 0]
print("정상 개수:", len(normal))
for f in FEATURES:
    print(f, round(normal[f].mean(), 3), round(normal[f].std(), 3), "전체/정상 표준편차:", round(df[f].std() / normal[f].std(), 2), "배")

# ── 문제 3 [중급] rms 의 Z-score 와 임계값 2·3
print("=== 문제 3 ===")
df["z_rms"] = (df["rms"] - normal["rms"].mean()) / normal["rms"].std()
print("가장 튄 줄:", int(df["z_rms"].idxmax()), "/ Z 범위:", round(df["z_rms"].min(), 2), "~", round(df["z_rms"].max(), 2))
truth = df[LABEL] == 1
for cut in (2, 3):
    picked = df["z_rms"].abs() > cut
    print("임계값", cut, "잡음", int(picked.sum()), "맞춤", int((picked & truth).sum()),
          "놓침", int((~picked & truth).sum()), "헛맞춤", int((picked & ~truth).sum()))

# ── 문제 4 [중급] 세 특징 종합 판정
print("=== 문제 4 ===")
truth = df[LABEL] == 1
is_any = pd.Series(False, index=df.index)
for f in FEATURES:
    over = ((df[f] - normal[f].mean()) / normal[f].std()).abs() > 3
    print(f, "|Z| > 3 :", int(over.sum()), "줄")
    is_any = is_any | over
print("종합 이상:", int(is_any.sum()), "맞춤", int((is_any & truth).sum()), "놓침", int((~is_any & truth).sum()),
      "헛맞춤", int((is_any & ~truth).sum()))
print("rms 하나가 놓친 이상:", int(((df["z_rms"].abs() <= 3) & truth).sum()))

# ── 문제 5 [고급] IsolationForest 로 점검 목록 만들기
print("=== 문제 5 ===")
X = df[FEATURES]
iso = IsolationForest(contamination=0.18, random_state=SEED)
iso.fit(X)
pred = iso.predict(X)
print("pred 에 든 값:", sorted(set(pred.tolist())))
anom = (pred == -1).astype(int)
print("이상 개수:", int(anom.sum()))
truth = (df[LABEL] == 1).to_numpy()
print("맞춤", int(((anom == 1) & truth).sum()), "놓침", int(((anom == 0) & truth).sum()), "헛맞춤", int(((anom == 1) & ~truth).sum()))
df["score"] = iso.score_samples(X)
top10 = df.sort_values("score").head(10)
print("Top 10 중 실제 이상:", int(top10[LABEL].sum()), "/ 1순위 줄:", int(top10.index[0]))
print("새 데이터 이상:", int((iso.predict(new[FEATURES]) == -1).sum()), "/", len(new))
