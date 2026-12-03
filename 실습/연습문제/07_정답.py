# =====================================================================
#  07단원. 결측치 - 연습문제 정답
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

df = pd.read_csv(dp("15_사출성형_공정.csv"), encoding="utf-8-sig")  # 250행 22열
log = pd.read_csv(dp("15_사출성형_로그.csv"), encoding="utf-8-sig")  # 16행 7열


# --- 문제 1 [초급] 빈 칸 세기 ---
print("\n[문제 1] 빈 칸 세기")


def q1():
    count = df.isna().sum()
    print("전체 빈 칸:", int(count.sum()))
    print("빈 칸 있는 열:", int((count > 0).sum()))


q1()


# --- 문제 2 [초급] 결측률 상위 3열 ---
print("\n[문제 2] 결측률 상위 3열")


def q2():
    ratio = (df.isna().mean() * 100).sort_values(ascending=False, kind="stable")
    print(ratio.head(3).round(1).to_string())


q2()


# --- 문제 3 [초급] 분모 확인 ---
print("\n[문제 3] 분모 확인")


def q3():
    s = log["배럴온도"]
    print("유효:", int(s.count()), "/ 빈 칸:", int(s.isna().sum()))
    print("mean():", round(float(s.mean()), 2))
    print("sum()/len():", round(float(s.sum() / len(s)), 2))


q3()


# --- 문제 4 [중급] 위장한 빈 칸 읽기 ---
print("\n[문제 4] 위장한 빈 칸 읽기")


def q4():
    rules = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}
    clean = pd.read_csv(dp("15_사출성형_로그.csv"), encoding="utf-8-sig", na_values=rules)
    print("빈 칸:", int(log.isna().sum().sum()), "->", int(clean.isna().sum().sum()))
    print("배럴온도 평균:", round(float(log["배럴온도"].mean()), 2), "->", round(float(clean["배럴온도"].mean()), 2))


q4()


# --- 문제 5 [중급] dropna 의 대가 ---
print("\n[문제 5] dropna 의 대가")


def q5():
    ways = {"dropna()": df.dropna(), "thresh=20": df.dropna(thresh=20), "subset=정답": df.dropna(subset=["불량여부"])}
    for name, t in ways.items():
        print(name, "| 행:", len(t), "| 불량률:", round(float(t["불량여부"].mean() * 100), 1))


q5()


# --- 문제 6 [중급] 평균 채우기와 중앙값 채우기 ---
print("\n[문제 6] 평균 채우기와 중앙값 채우기")


def q6():
    s = df["최대사출속도"]
    for name, t in (("원본", s), ("평균채움", s.fillna(s.mean())), ("중앙값채움", s.fillna(s.median()))):
        print(name, "| 평균:", round(float(t.mean()), 2), "| 표준편차:", round(float(t.std()), 2))


q6()


# --- 문제 7 [고급] 그룹별 중앙값 채우기 ---
print("\n[문제 7] 그룹별 중앙값 채우기")


def q7():
    med = df.groupby("사출기")["전환압력"].transform("median")
    filled = df["전환압력"].fillna(med)
    print(df.groupby("사출기")["전환압력"].median().round(2).to_string())
    print("채운 칸:", int(df["전환압력"].isna().sum() - filled.isna().sum()))
    print("남은 빈 칸:", int(filled.isna().sum()))
    print("채운 뒤 평균:", round(float(filled.mean()), 2))


q7()


# --- 문제 8 [고급] 열 제거 + 중앙값 채우기 + 기록 ---
print("\n[문제 8] 열 제거 + 중앙값 채우기 + 기록")


def q8():
    features = [c for c in df.columns if c not in ["측정시각", "사출기", "불량여부"]]
    rate = df[features].isna().mean()
    drop_cols = rate[rate >= 0.40].index.tolist()
    out = df.drop(columns=drop_cols).copy()
    records = []
    for c in [c for c in features if c not in drop_cols]:
        n = int(out[c].isna().sum())
        if n > 0:
            value = float(out[c].median())
            out[c] = out[c].fillna(value)
            records.append({"열": c, "채운칸수": n, "대체값": round(value, 2)})
    rec = pd.DataFrame(records).sort_values("채운칸수", ascending=False, kind="stable")
    print("제거한 열:", drop_cols)
    print("모양:", out.shape)
    print("채운 칸:", int(rec["채운칸수"].sum()), "/ 남은 빈 칸:", int(out.isna().sum().sum()))
    print(rec.head(3).to_string(index=False))
    assert out.isna().sum().sum() == 0


q8()


# --- 문제 9 [고급] 시간순 데이터의 앞값 채우기 ---
print("\n[문제 9] 시간순 데이터의 앞값 채우기")


def q9():
    t = pd.read_csv(dp("15_사출성형_로그.csv"), encoding="utf-8-sig", na_values={"배럴온도": [999]})
    filled = t.groupby("사출기")["배럴온도"].ffill(limit=1)
    filled = t["배럴온도"].fillna(filled)
    print("빈 칸:", int(t["배럴온도"].isna().sum()), "->", int(filled.isna().sum()))
    view = t.loc[t["배럴온도"].isna(), ["측정시각", "사출기"]].copy()
    view["채운값"] = filled[t["배럴온도"].isna()]
    print(view.to_string(index=False))


q9()
