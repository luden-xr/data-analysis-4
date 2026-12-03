# =====================================================================
#  08단원. 이상치와 중복 데이터 - 연습문제 정답
#  초급 1~2 / 중급 3~4 / 고급 5
# =====================================================================

import os
import pandas as pd


def dp(name):
    """data 폴더 안 파일의 경로를 찾아 줍니다 (원본 단원 파일의 dp 와 같은 방식).
    이 파일은 실습/연습문제 안에 있어서 두 칸 위 후보를 하나 더 넣었습니다.
    """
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

cast = pd.read_csv(dp("16_diecasting.csv"), encoding="utf-8-sig")  # 주조 표 202행 7열 (상태 1=이상)
weld = pd.read_csv(dp("16_welding.csv"), encoding="utf-8-sig")  # 용접 표 162행 6열 (판정 0=불량)


# --- 문제 1 [초급] 사분위수 ---
print("\n[문제 1] 사분위수")


def q1():
    s = cast["주조압력"]
    print("유효:", int(s.count()), "/ 빈 칸:", int(s.isna().sum()))
    for p in (0.25, 0.50, 0.75):
        print(p, "->", float(s.quantile(p)))


q1()


# --- 문제 2 [초급] IQR 경계 ---
print("\n[문제 2] IQR 경계")


def q2():
    s = weld["가압력"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    print("IQR:", float(iqr))
    print("경계:", float(lo), "~", float(hi))
    print("경계 밖:", int(((s < lo) | (s > hi)).sum()))


q2()


# --- 문제 3 [중급] 경계 분류와 라벨 대조 ---
print("\n[문제 3] 경계 분류와 라벨 대조")


def q4():
    s = cast["실린더압력"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    zone = pd.Series("경계 안", index=cast.index, name="IQR분류")
    zone[s.isna()] = "미측정"
    zone[(s < lo) | (s > hi)] = "경계 밖"
    print(pd.crosstab(zone, cast["상태"]).to_string())


q4()


# --- 문제 4 [중급] 제거와 clip 비교 ---
print("\n[문제 4] 제거와 clip 비교")


def q5():
    s = weld["통전전류"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    far = (s < lo) | (s > hi)
    for name, t in (("원본", s), ("제거", s[~far]), ("clip", s.clip(lower=lo, upper=hi))):
        print(name, "| 줄:", len(t), "| 평균:", round(float(t.mean()), 2), "| 표준편차:", round(float(t.std()), 2))
    print("판정0:", int((weld["판정"] == 0).sum()), "->", int((weld.loc[~far, "판정"] == 0).sum()))


q5()


# --- 문제 5 [고급] 요약 함수 만들기 ---
print("\n[문제 5] 요약 함수 만들기")


def q7():
    def report(frame, cols):
        rows = []
        any_far = pd.Series(False, index=frame.index)
        for c in cols:
            s = frame[c]
            q1, q3 = s.quantile(0.25), s.quantile(0.75)
            lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
            far = (s < lo) | (s > hi)
            any_far = any_far | far
            rows.append({"아래경계": round(float(lo), 2), "위경계": round(float(hi), 2), "경계밖": int(far.sum())})
        return pd.DataFrame(rows, index=cols), any_far

    table, any_far = report(weld, ["용접전압", "용접전류", "통전전압", "통전전류", "가압력"])
    print(table.to_string())
    print("한 열이라도 경계 밖:", int(any_far.sum()))
    print("그중 판정0:", int((any_far & (weld["판정"] == 0)).sum()))


q7()
