# 05단원 Pandas - 고르기·정렬·합치기 - 연습문제 정답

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

shot = pd.read_csv(dp("13_diecasting_shot.csv"), encoding="utf-8-sig")
master = pd.read_csv(dp("13_diecasting_master.csv"), encoding="utf-8-sig")
small = pd.read_csv(dp("13_diecasting_small.csv"), encoding="utf-8-sig")

# ---- 문제 1 [초급] loc 과 iloc
print("[문제 1]")
print(small.loc[0:4, ["설비ID", "품질등급"]].to_string())
print(small.iloc[0:5, 0:3].to_string())

# ---- 문제 2 [초급] 불량만 고르기
print("[문제 2]")
bad = shot.loc[shot["품질등급"] == "불량", ["샷", "설비ID", "품질등급"]]
print(len(bad))
print(bad.head().to_string())

# ---- 문제 3 [중급] 조건 두 개
print("[문제 3]")
cond = (shot["설비ID"].isin(["DIE-A-01", "DIE-A-02"])) & (shot["품질등급"] != "양품")
picked = shot[cond]
print(len(picked))
print(picked["설비ID"].value_counts().to_string())

# ---- 문제 4 [중급] 구간과 정렬
print("[문제 4]")
low = shot[shot["실린더압력"] < 200].sort_values(["실린더압력", "샷"])
print(len(low))
print(low[["샷", "설비ID", "실린더압력", "품질등급"]].head().to_string())

# ---- 문제 5 [고급] 합치기 검산
print("[문제 5]")
o = pd.merge(shot, master, on="설비ID", how="outer", indicator=True)
print(o["_merge"].value_counts().to_string())
print(o.loc[o["_merge"] == "right_only", "설비ID"].tolist())
