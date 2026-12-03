# 04단원 Pandas - 표 열기와 구조 보기 - 연습문제 정답

import os
import pandas as pd


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (단원 파일의 dp 와 같은 방식)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "..", "data", name),  # 실습/연습문제 는 data 보다 두 칸 아래
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)

COMP = dp("12_metro_compressor.csv")
SMALL = dp("12_metro_small.csv")
DIGI = dp("12_metro_digital.csv")
SEMI = dp("12_metro_compressor_semicolon.csv")

# ---- 문제 1 [초급] 표 열고 크기 보기
print("[문제 1]")
df = pd.read_csv(COMP, encoding="utf-8-sig")
print(df.shape)
print(list(df.columns))

# ---- 문제 2 [초급] 한 겹과 두 겹
print("[문제 2]")
small = pd.read_csv(SMALL, encoding="utf-8-sig")
one = small["오일온도"]
two = small[["오일온도"]]
print(type(one).__name__, one.shape)
print(type(two).__name__, two.shape)

# ---- 문제 3 [초급] 글자 열 세기
print("[문제 3]")
df = pd.read_csv(COMP, encoding="utf-8-sig")
print(df["가동상태"].value_counts().to_string())
print(df["가동상태"].nunique())

# ---- 문제 4 [중급] 세미콜론 파일 골라 읽기
print("[문제 4]")
semi = pd.read_csv(SEMI, encoding="utf-8-sig", sep=";",
                   usecols=["측정시각", "오일온도", "모터전류"], index_col="측정시각")
print(semi.shape)
print(semi.head(3))

# ---- 문제 5 [중급] 빈 칸의 분모
print("[문제 5]")
df = pd.read_csv(COMP, encoding="utf-8-sig")
print(df.isna().sum().to_string())
print(len(df), df["오일온도"].count(), "%.4f" % df["오일온도"].mean())

# ---- 문제 6 [중급] 평균과 중앙값
print("[문제 6]")
amp = pd.read_csv(COMP, encoding="utf-8-sig")["모터전류"]
print("%.4f %.2f %.1f" % (amp.mean(), amp.median(), amp.mean() / amp.median()))

# ---- 문제 7 [고급] 시각을 시간으로 읽기
print("[문제 7]")
timed = pd.read_csv(COMP, encoding="utf-8-sig", parse_dates=["측정시각"])
t = timed["측정시각"]
print(t.min())
print(t.max())
print(t.max() - t.min())

# ---- 문제 8 [고급] 0/1 신호 요약
print("[문제 8]")
digi = pd.read_csv(DIGI, encoding="utf-8-sig")
for c in ["압축기", "타워", "저압스위치"]:
    print(c, "%.1f" % (digi[c].mean() * 100), "%.3f" % digi[c].std())

# ---- 문제 9 [고급] 구조 요약표 만들기
print("[문제 9]")
df = pd.read_csv(COMP, encoding="utf-8-sig")
scan = pd.DataFrame({"값있는칸": df.count(), "빈칸": df.isna().sum(), "종류수": df.nunique()})
scan["빈칸비율%"] = (scan["빈칸"] / len(df) * 100).round(1)
print(scan.to_string())
