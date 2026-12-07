# 17단원 머신러닝 최소 개념과 Z-score 연습문제 - 정답

import os

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score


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


sound = pd.read_csv(dp("25_mimii_features.csv"), encoding="utf-8-sig")    # 104줄 · 소리 특징 3개 + label
engine = pd.read_csv(dp("25_cmapss_sample.csv"), encoding="utf-8-sig")    # 40줄 · 엔진 1대의 사이클 기록
FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]   # 소리 표의 피처 세 개
LABEL = "label"              # 소리 표의 라벨(정답) 열. 1 이면 이상
TARGET = "failure_soon"      # 엔진 표의 라벨(정답) 열. 1 이면 고장 임박
THRESHOLD = 3                # Z-score 임계값

# ── 문제 1 [초급] 표 두 개와 라벨 비율
print("=== 문제 1 ===")
for name, table, col in (("소리 표", sound, LABEL), ("엔진 표", engine, TARGET)):
    print(name, "크기:", table.shape)
    print(name, "라벨 값별 줄 수:", table[col].value_counts().to_dict())
    print(name, "라벨 1 비율:", round(float(table[col].mean()) * 100, 1), "%")

# ── 문제 2 [초급] 아무것도 안 배우는 모델의 정확도
print("=== 문제 2 ===")
X = sound[FEATURES]
y = sound[LABEL]
lazy = DummyClassifier(strategy="most_frequent")
lazy.fit(X, y)
guess = lazy.predict(X)
print("예측값의 종류:", sorted(set(guess.tolist())))
print("정확도:", round(accuracy_score(y, guess) * 100, 1), "%")
print("이상 중 맞힌 줄:", int(((guess == 1) & (y == 1)).sum()))

# ── 문제 3 [중급] 정상 기준 vs 전체 기준
print("=== 문제 3 ===")
truth = sound[LABEL] == 1
for name, rows in (("정상 기준", sound[sound[LABEL] == 0]), ("전체 기준", sound)):
    center, spread = rows["rms"].mean(), rows["rms"].std()
    picked = ((sound["rms"] - center) / spread).abs() > THRESHOLD
    print(name, "평균", round(center, 4), "표준편차", round(spread, 4))
    print(name, "잡음", int(picked.sum()), "맞춤", int((picked & truth).sum()),
          "놓침", int((~picked & truth).sum()), "헛맞춤", int((picked & ~truth).sum()))

# ── 문제 4 [중급] Z-score 열을 만들고 임계값 바꿔 보기
print("=== 문제 4 ===")
ok = sound.loc[sound[LABEL] == 0, "rms"]
sound["z_rms"] = ((sound["rms"] - ok.mean()) / ok.std()).abs()
print("z_rms 최댓값:", round(sound["z_rms"].max(), 2))
truth = sound[LABEL] == 1
for cut in (2, 3, 30):
    picked = sound["z_rms"] > cut
    print("임계값", cut, "잡음", int(picked.sum()), "맞춤", int((picked & truth).sum()),
          "놓침", int((~picked & truth).sum()), "헛맞춤", int((picked & ~truth).sum()))

# ── 문제 5 [고급] 엔진 경보는 몇 사이클 먼저 울리나
print("=== 문제 5 ===")
early = engine[engine["cycle"] <= 20]
center, spread = early["sensor_2"].mean(), early["sensor_2"].std()
print("기준 평균", round(center, 4), "표준편차", round(spread, 4))
alarm = ((engine["sensor_2"] - center) / spread).abs() > THRESHOLD
cycles = engine.loc[alarm, "cycle"].tolist()
print("경보 사이클:", cycles)
first = min(cycles)
print("첫 경보:", first, "/ 그때 RUL:", int(engine.loc[engine["cycle"] == first, "RUL"].iloc[0]))
label_start = int(engine.loc[engine[TARGET] == 1, "cycle"].min())
print("라벨이 1 로 바뀌는 사이클:", label_start, "/ 경보가", label_start - first, "사이클 먼저")
truth = engine[TARGET] == 1
print("맞춤", int((alarm & truth).sum()), "놓침", int((~alarm & truth).sum()), "헛맞춤", int((alarm & ~truth).sum()))
