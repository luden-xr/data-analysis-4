# 02 단원 연습문제 정답 - NumPy 배열과 묶음계산

import csv
import os
import numpy as np


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 함수"""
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


MCT = dp("10_mct_tool.csv")
np.set_printoptions(suppress=True)

# ---- 문제 1 (초급) ----
print("[문제 1]")
data = np.loadtxt(MCT, delimiter=",", skiprows=1, encoding="utf-8-sig")
with open(MCT, encoding="utf-8-sig") as f:
    head = next(csv.reader(f))
print(head)
print(data.shape, data.ndim, data.size, data.dtype)
print(data[0])
print(data[-1])

# ---- 문제 2 (초급) ----
print("[문제 2]")
cur = data[:, 3]
print("평균:", round(cur.mean(), 2))
print("중앙값:", np.median(cur))
print("최소/최대:", cur.min(), cur.max())
print("표준편차:", round(cur.std(), 2))

# ---- 문제 3 (초급) ----
print("[문제 3]")
t10 = data[:10, 2]
f10 = t10 * 1.8 + 32
print(t10)
print(f10)
print(f10.reshape(2, 5))

# ---- 문제 4 (중급) ----
print("[문제 4]")
high = cur > 50
print("건수:", high.sum())
print("비율:", round(high.mean() * 100, 1), "%")
print("줄 번호:", np.where(high)[0])
print(data[high])

# ---- 문제 5 (중급) ----
print("[문제 5]")
usual = data[:, 4] == 4603
tq = data[:, 5]
for label, m in (("4603", usual), ("그 외", ~usual)):
    print(label, m.sum(), "줄 / 전류", round(cur[m].mean(), 2), "/ 토크", round(tq[m].mean(), 2))
print("검산:", usual.sum() + (~usual).sum() == len(data))

# ---- 문제 6 (중급) ----
print("[문제 6]")
body = data[:, 1:]
means = body.mean(axis=0)
meds = np.median(body, axis=0)
print(head[1:])
print(np.round(means, 2))
print(np.round(meds, 2))
gap = np.abs(means - meds)
print("차이가 가장 큰 열:", head[1:][np.where(gap == gap.max())[0][0]])

# ---- 문제 7 (고급) ----
print("[문제 7]")
lo = body.min(axis=0)
hi = body.max(axis=0)
scaled = (body - lo) / (hi - lo)
print(scaled.shape)
print(scaled.min(axis=0))
print(scaled.max(axis=0))
print(np.round(scaled[0], 3))

# ---- 문제 8 (고급) ----
print("[문제 8]")
z = (body - body.mean(axis=0)) / body.std(axis=0)
over = np.abs(z) > 2
print("열별 개수:", over.sum(axis=0))
bad = over.sum(axis=1) > 0
print("걸린 줄 수:", bad.sum())
print("줄 번호:", np.where(bad)[0])

# ---- 문제 9 (고급) ----
print("[문제 9]")
blocks = cur.reshape(8, 5)
print(np.round(blocks.mean(axis=1), 2))
spans = blocks.max(axis=1) - blocks.min(axis=1)
print(np.round(spans, 2))
print("범위 10 초과 묶음:", np.where(spans > 10)[0])
print("전류>50 & 토크>100:", ((cur > 50) & (data[:, 5] > 100)).sum(), "건")
print("버림 합:", cur.astype(int).sum(), "/ 반올림 합:", np.round(cur).sum())
