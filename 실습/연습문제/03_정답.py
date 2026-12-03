# 03 단원 연습문제 정답 - NumPy 센서데이터와 이상탐지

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


DIE = dp("11_diecasting_series.csv")
COOL = dp("11_hydraulic_cooler.csv")
np.set_printoptions(suppress=True)

# ---- 문제 1 (초급) ----
print("[문제 1]")
cyl = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
pair = np.column_stack([cyl, inj])
print(pair.shape, pair.ndim)
print(pair[:3])
print(pair.mean(axis=0))

# ---- 문제 2 (초급) ----
print("[문제 2]")
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
vib = cool[:, 2]
print(cool.shape)
print(np.isnan(cool).sum())
print(np.isnan(cool).sum(axis=0))
print(cool[np.isnan(vib), 0].astype(int))

# ---- 문제 3 (초급) ----
print("[문제 3]")
print(vib.mean())
print(round(np.nanmean(vib), 4))
print(np.nanmax(vib))
print((~np.isnan(vib)).sum())

# ---- 문제 4 (중급) ----
print("[문제 4]")
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print("전:", round(np.nanmean(vib), 4), round(np.nanstd(vib), 4))
print("후:", round(filled.mean(), 4), round(filled.std(), 4))
print("원본 결측:", np.isnan(vib).sum())

# ---- 문제 5 (중급) ----
print("[문제 5]")
eff = cool[:, 3]
cycle = cool[:, 0]
zabs = np.abs((eff - eff.mean()) / eff.std())
print(round(zabs.max(), 2), int(cycle[zabs.argmax()]))
for t in (2, 3):
    print(t, (zabs > t).sum(), cycle[zabs > t].astype(int))

# ---- 문제 6 (중급) ----
print("[문제 6]")
power = cool[:, 4]
lo, hi = power.min(), power.max()
print(np.round((power - lo) / (hi - lo), 3)[:5])
new = (np.array([30.0, 65.0]) - lo) / (hi - lo)
print(np.round(new, 3))
print(np.round(np.clip(new, 0, 1), 3))

# ---- 문제 7 (고급) ----
print("[문제 7]")
die = np.loadtxt(DIE, delimiter=",", skiprows=1, encoding="utf-8-sig")
tick = die[:, 0]
x = die[:, 1:]
over = np.abs((x - x.mean(axis=0)) / x.std(axis=0)) > 3
print(over.sum(axis=0))
names = ["사이클타임", "실린더압력", "주조압력", "형체력"]
for i in range(4):
    print(names[i], tick[over[:, i]].astype(int))
print("전체:", tick[over.sum(axis=1) > 0].astype(int))

# ---- 문제 8 (고급) ----
print("[문제 8]")
oil = cool[:, 1]
q1, q3 = np.percentile(oil, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
out_iqr = (oil < low) | (oil > high)
out_z = np.abs(oil - oil.mean()) / oil.std() > 3
print("경계:", round(low, 2), round(high, 2))
print("IQR:", out_iqr.sum(), cycle[out_iqr].astype(int))
print("Z:", out_z.sum(), cycle[out_z].astype(int))
print("같은가:", np.array_equal(out_iqr, out_z))

# ---- 문제 9 (고급) ----
print("[문제 9]")
def iterate_z(values, limit):
    mask = np.ones(values.size, dtype=bool)
    for turn in range(10):
        m, s = values[mask].mean(), values[mask].std()
        new_mask = np.abs(values - m) / s <= limit
        if np.array_equal(new_mask, mask):
            break
        mask = new_mask
    return mask


for label, v in (("사이클타임", die[:, 1]), ("oil_temperature", oil)):
    once = (np.abs(v - v.mean()) / v.std() > 3).sum()
    keep = iterate_z(v, 3)
    print(label, "1회", once, "개 / 반복", (~keep).sum(), "개", np.where(~keep)[0])
    print("  평균", round(v[keep].mean(), 3), "표준편차", round(v[keep].std(), 3))
