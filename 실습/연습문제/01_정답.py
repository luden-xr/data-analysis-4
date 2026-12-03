# 01 단원 연습문제 정답 - 데이터 분석이란

import csv
import os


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


LOT = dp("17_열처리.csv")
PROC = dp("17_열처리_공정.csv")

# ---- 문제 1 (초급) ----
print("[문제 1]")
with open(LOT, encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)
print("열 이름:", header)
print("행 수:", len(rows), "/ 열 수:", len(header))
print("첫 줄:", rows[0])

# ---- 문제 2 (초급) ----
print("[문제 2]")
temps = [float(row[2]) for row in rows]
print(f"평균: {sum(temps) / len(temps):.2f}")
print("최대:", max(temps), "/ 최소:", min(temps))
print(f"범위: {max(temps) - min(temps):.1f}")

# ---- 문제 3 (중급) ----
print("[문제 3]")
def mean_spread(values):
    avg = sum(values) / len(values)
    return avg, sum(abs(v - avg) for v in values) / len(values)


for lot in ("로트A", "로트B", "로트C"):
    m, s = mean_spread([float(row[3]) for row in rows if row[1] == lot])
    print(f"{lot} 평균 {m:.2f} / 흔들림 {s:.2f}")

# ---- 문제 4 (중급) ----
print("[문제 4]")
top5 = sorted(rows, key=lambda row: -float(row[3]))[:5]
for row in top5:
    print(row[0], row[1], row[3], row[5])

# ---- 문제 5 (고급) ----
print("[문제 5]")
ops = [float(row[3]) for row in rows]
op_avg, op_spread = mean_spread(ops)
print(f"평균 {op_avg:.2f} / 흔들림 {op_spread:.2f}")
for k in (1.5, 2, 3):
    far = [row for row in rows if abs(float(row[3]) - op_avg) > k * op_spread]
    print(f"{k}배 초과: {len(far)}건")
    if k == 2:
        for row in far:
            print("  ", row[0], row[1], row[3], row[5])
