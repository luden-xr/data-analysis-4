# =====================================================================
#  08단원. 이상치와 중복 데이터 - 연습문제 정답
#  초급 1~3 / 중급 4~6 / 고급 7~9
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


# --- 문제 3 [초급] 중복 세기 ---
print("\n[문제 3] 중복 세기")


def q3():
    print("중복:", int(cast.duplicated().sum()))
    print("keep=False:", int(cast.duplicated(keep=False).sum()))
    print("제거 후:", cast.drop_duplicates().shape)
    print("샷:", sorted(cast.loc[cast.duplicated(keep=False), "샷"].unique().tolist()))


q3()


# --- 문제 4 [중급] 경계 분류와 라벨 대조 ---
print("\n[문제 4] 경계 분류와 라벨 대조")


def q4():
    s = cast["실린더압력"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    zone = pd.Series("경계 안", index=cast.index, name="IQR분류")
    zone[s.isna()] = "미측정"
    zone[(s < lo) | (s > hi)] = "경계 밖"
    print(pd.crosstab(zone, cast["상태"]).to_string())


q4()


# --- 문제 5 [중급] 제거와 clip 비교 ---
print("\n[문제 5] 제거와 clip 비교")


def q5():
    s = weld["통전전류"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    far = (s < lo) | (s > hi)
    for name, t in (("원본", s), ("제거", s[~far]), ("clip", s.clip(lower=lo, upper=hi))):
        print(name, "| 줄:", len(t), "| 평균:", round(float(t.mean()), 2), "| 표준편차:", round(float(t.std()), 2))
    print("판정0:", int((weld["판정"] == 0).sum()), "->", int((weld.loc[~far, "판정"] == 0).sum()))


q5()


# --- 문제 6 [중급] subset 과 keep ---
print("\n[문제 6] subset 과 keep")


def q6():
    meas = ["실린더압력", "주조압력", "사이클타임", "비스킷두께", "형체력"]
    blank = cast[meas].isna().all(axis=1)
    goes = cast.duplicated(subset=meas)
    print("지워지는 줄:", int(goes.sum()), "/ 그중 빈 줄:", int((goes & blank).sum()))
    for keep in ("first", "last"):
        t = cast.drop_duplicates(subset=meas, keep=keep)
        print(keep, "-> 샷", t.loc[t[meas].isna().all(axis=1), "샷"].tolist())


q6()


# --- 문제 7 [고급] 요약 함수 만들기 ---
print("\n[문제 7] 요약 함수 만들기")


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


# --- 문제 8 [고급] 반복해서 깎아 내기 ---
print("\n[문제 8] 반복해서 깎아 내기")


def q8():
    rest = cast.drop_duplicates()["사이클타임"].dropna()
    for turn in range(1, 6):
        q1, q3 = rest.quantile(0.25), rest.quantile(0.75)
        lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        far = (rest < lo) | (rest > hi)
        print(turn, "회 | 개수:", len(rest), "| 위 경계:", round(float(hi), 3), "| 경계 밖:", int(far.sum()))
        if far.sum() == 0:
            break
        rest = rest[~far]


q8()


# --- 문제 9 [고급] 처리 파이프라인 ---
print("\n[문제 9] 처리 파이프라인")


def q9():
    step1 = cast.drop_duplicates()
    s = step1["형체력"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    blanked = s.mask((s < lo) | (s > hi))
    mid = blanked.median()
    result = step1.copy()
    result["형체력"] = blanked.fillna(mid)
    print("줄 수:", len(cast), "->", len(step1))
    print("빈 칸:", int(s.isna().sum()), "->", int(blanked.isna().sum()), "->", int(result["형체력"].isna().sum()))
    print("중앙값:", float(mid))
    print("평균:", round(float(s.mean()), 2), "->", round(float(result["형체력"].mean()), 2))
    print("상태 열 동일:", result["상태"].equals(step1["상태"]))


q9()
