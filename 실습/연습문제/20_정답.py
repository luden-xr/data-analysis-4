# 20단원 분류 평가와 혼동행렬 연습문제 - 정답

import os

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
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


df = pd.read_csv(dp("28_cmapss_fd001_sample.csv"), encoding="utf-8-sig")   # 센서 6개 + RUL + failure_soon
FEATURES = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]
X = df[FEATURES]            # 문제지
y = df["failure_soon"]      # 정답지 (1 = 고장 임박, RUL 30 이하)

# ── 문제 1 [초급] 설비 6대로 네 칸 세기
print("=== 문제 1 ===")
y_true = [1, 0, 1, 1, 0, 0]
y_hat = [1, 0, 0, 1, 1, 0]
print("정확도:", round(accuracy_score(y_true, y_hat), 4))
tn, fp, fn, tp = confusion_matrix(y_true, y_hat).ravel()
print("tn fp fn tp:", tn, fp, fn, tp)
print("정밀도:", round(precision_score(y_true, y_hat), 4))
print("재현율:", round(recall_score(y_true, y_hat), 4))

# ── 문제 2 [초급] 정확도와 베이스라인 나란히
print("=== 문제 2 ===")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
model = RandomForestClassifier(random_state=42).fit(X_train, y_train)
y_pred = model.predict(X_test)
dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
acc = accuracy_score(y_test, y_pred)
base = dummy.score(X_test, y_test)
print("평가용:", len(y_test), "/ 고장 임박:", int(y_test.sum()))
print("숲 정확도:", round(acc, 4))
print("베이스라인 정확도:", round(base, 4))
print("차이(%p):", round((acc - base) * 100, 2))

# ── 문제 3 [중급] 혼동행렬과 정밀도·재현율·F1
print("=== 문제 3 ===")
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
print("TP", tp, "FN", fn, "FP", fp, "TN", tn)
precision = tp / (tp + fp)
recall = tp / (tp + fn)
f1 = 2 * precision * recall / (precision + recall)
print("정밀도:", round(precision, 4), "/ 함수:", round(precision_score(y_test, y_pred), 4))
print("재현율:", round(recall, 4), "/ 함수:", round(recall_score(y_test, y_pred), 4))
print("F1:", round(f1, 4), "/ 함수:", round(f1_score(y_test, y_pred), 4))
missed = y_test[(y_test == 1) & (y_pred == 0)].index
print("놓친 고장 중 RUL 10 이하:", int((df.loc[missed, "RUL"] <= 10).sum()), "대")

# ── 문제 4 [중급] 임계값 다이얼 돌리기
print("=== 문제 4 ===")
proba = model.predict_proba(X_test)[:, 1]
for t in [0.2, 0.3, 0.5, 0.7]:
    pt = (proba >= t).astype(int)
    print("임계값", t, "경보", int(pt.sum()), "재현율", round(recall_score(y_test, pt), 3), "정밀도", round(precision_score(y_test, pt), 3))
print("확률이 딱 0.5 인 설비:", int((proba == 0.5).sum()))
print("predict() 경보:", int(y_pred.sum()))

# ── 문제 5 [고급] 비용이 고르는 임계값
print("=== 문제 5 ===")
grid = np.arange(1, 100) / 100
loss_a, loss_b = [], []
for t in grid:
    tn_t, fp_t, fn_t, tp_t = confusion_matrix(y_test, (proba >= t).astype(int)).ravel()
    loss_a.append(500 * fn_t + 10 * fp_t)
    loss_b.append(100 * fn_t + 50 * fp_t)
for name, loss in (("A", pd.Series(loss_a, index=grid)), ("B", pd.Series(loss_b, index=grid))):
    t = loss.idxmin()
    print("가정", name, "최적 임계값", t, "손실", int(loss.min()), "경보", int((proba >= t).sum()))
for t in grid:
    if (proba >= t).sum() <= 50:
        print("경보 50건 이하 첫 임계값:", t, "재현율", round(recall_score(y_test, (proba >= t).astype(int)), 3))
        break
