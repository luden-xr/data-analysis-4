# 19단원 고장 임박 예측 - RUL 과 랜덤 포레스트 연습문제 - 정답

import os

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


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


df = pd.read_csv(dp("27_cmapss_fd001_sample.csv"))   # 엔진 20대 (unit_id, cycle, 센서 6개, RUL)
FEATURES = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]   # 모델에 줄 센서 6개

# ── 문제 1 [초급] 엔진 표 첫인사
print("=== 문제 1 ===")
print("크기:", df.shape)
print("엔진 대수:", df["unit_id"].nunique())
life = df.groupby("unit_id")["cycle"].max()
print("가장 짧은 / 긴 수명:", life.min(), life.max())
print("엔진 1 의 수명:", life[1])
print("RUL 범위:", df["RUL"].min(), df["RUL"].max())

# ── 문제 2 [초급] 곧 고장 라벨 만들기
print("=== 문제 2 ===")
df["failure_soon"] = (df["RUL"] <= 30).astype(int)
counts = df["failure_soon"].value_counts()
print("0 개수:", counts[0], "/ 1 개수:", counts[1])
print("1 비율:", round(df["failure_soon"].mean(), 4))
print("'전부 0' 점수(%):", round(counts[0] / len(df) * 100, 1))

# ── 문제 3 [중급] 임계값을 바꾸면 라벨이 바뀐다
print("=== 문제 3 ===")
for th in [20, 30, 50]:
    ones = int((df["RUL"] <= th).sum())
    per = df[df["RUL"] <= th].groupby("unit_id").size().unique().tolist()
    print("임계값", th, "-> 1 이", ones, "줄 / 엔진마다", per, "/ 전부 0 이면", round((len(df) - ones) / len(df) * 100, 1), "%")

# ── 문제 4 [중급] 숲을 키우고 공짜 점수와 비교
print("=== 문제 4 ===")
X = df[FEATURES]
y = df["failure_soon"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
lazy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
print("학습 / 평가 줄 수:", len(X_train), len(X_test))
print("숲 정확도(%):", round(accuracy_score(y_test, y_pred) * 100, 1))
print("전부 0 정확도(%):", round(accuracy_score(y_test, lazy.predict(X_test)) * 100, 1))
yt = y_test.to_numpy()
print("맞춤", int(((y_pred == 1) & (yt == 1)).sum()), "놓침", int(((y_pred == 0) & (yt == 1)).sum()),
      "헛맞춤", int(((y_pred == 1) & (yt == 0)).sum()))

# ── 문제 5 [고급] 중요도와 점검 우선순위 표
print("=== 문제 5 ===")
importance = pd.Series(model.feature_importances_, index=FEATURES).sort_values(ascending=False)
print("1위 / 맨 아래 센서:", importance.index[0], importance.index[-1])
print("1위 중요도:", round(importance.iloc[0], 3))
proba = model.predict_proba(X_test)[:, 1]
print("곧고장확률 0.9 이상:", int((proba >= 0.9).sum()), "줄")
where = df.loc[X_test.index, ["unit_id", "cycle", "RUL"]].reset_index(drop=True)
where["확률"] = proba
top = where[y_pred == 1].sort_values("확률", ascending=False, kind="stable").head(5)
print("먼저 볼 5줄의 엔진:", top["unit_id"].tolist())
print("그 5줄의 RUL:", top["RUL"].tolist())
