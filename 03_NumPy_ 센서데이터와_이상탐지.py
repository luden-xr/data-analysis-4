import os
import time
import numpy as np


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아 주는 작은 도우미 함수
    "data/17_열처리.csv" 지금 있는 폴더 아래의 data를 뜻함.
    그래서 터미널이 어느 폴더에 서 있느냐에 따라 같은 코드가 되기도 하고
    FileNotFoundError 가 나기도 한다!
    """

    here = os.path.dirname(os.path.abspath(__file__))
    # ★쉬운 설명: for 로 '파일이 있을 만한 곳' 후보를 하나씩 뒤져보는 거야~
    #   · os.path.join = 폴더 이름과 파일 이름을 경로 모양으로 이어 붙여줘
    #   · ( 후보1, 후보2, 후보3 ) 은 튜플이야. c 에 하나씩 차례로 들어와!
    #   · os.path.exists(c) 가 True 면 바로 return c 하고 함수 끝. ".." 은 한 칸 위 폴더야 ㅎㅎ
    #   예) [name for name in ("a.csv", "b.csv") if name.startswith("b")][0]  → 'b.csv'
    # ★자세한 설명: for 는 튜플에 든 경로 글자(str) 3개를 순서대로 c 에 넣고, os.path.exists 가 True 인 첫 후보에서 return 으로 함수를 끝내
    #   순서가 곧 우선순위야. 앞 후보가 있으면 뒤 후보는 아예 확인하지 않아
    #   · 세 후보가 다 없으면 for 가 끝나고 그 뒤 코드로 넘어가. 거기서 아무것도 안 돌려주면 None 이 돌아와서, 나중에 open(None) 에서 TypeError 가 날 수 있어
    #   · os.path.join 은 글자만 이어 붙일 뿐이라 '..' 을 실제로 정리하지 않아. 정리하려면 os.path.normpath 를 써
    #   예) os.path.normpath("a/b/../c").replace("\\", "/")  → 'a/c'
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):

        if os.path.exists(c):
            return c
    return os.path.join("data", name)


DIE = dp("11_diecasting_series.csv")
COOL = dp("11_hydraulic_cooler.csv")
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs3", "03_NumPy_이상탐지"
)

OUT_SHOW = "outputs/03_NumPy_이상탐지"
# ★쉬운 설명: os.makedirs = 폴더 만들어 줘! 중간 폴더가 없으면 그것까지 만들어~
#   · exist_ok=True 는 "이미 있어도 화내지 마" 라는 뜻이야
#   · 이걸 빼먹으면 두 번째 실행부터 FileExistsError 가 나. 자주 하는 실수!
# ★자세한 설명: os.makedirs(경로) 는 경로에 들어 있는 폴더를 위에서부터 차례로 만들고 None 을 돌려줘. 한 단계만 만드는 os.mkdir 과 달리 중간 폴더도 만들어
#   exist_ok=True 면 이미 있을 때 조용히 넘어가. 기본값은 False 라서 이미 있으면 FileExistsError
#   · 같은 이름의 '파일'이 이미 있으면 exist_ok=True 여도 FileExistsError 가 나
#   · pathlib 으로는 Path(OUT).mkdir(parents=True, exist_ok=True) 가 같은 일이야
#   예) os.path.isdir(".")  → True
os.makedirs(OUT, exist_ok=True)


# ===============================================
# 0.오늘 쓰는 두 파일 - 열 이름이 한쪽은 한글, 한쪽은 영어
# ===============================================
# 분석을 시작하기 전에 파일의 첫 줄(열 이름)부터 봅니다.
# 헤더 = 표의 첫 줄
print("=" * 60)
print("[0] 오늘 쓰는 파일 두 개의 첫 줄")

# ★쉬운 설명: 파일을 열어서 '첫 줄 하나만' 읽어오는 한 줄짜리 코드야~
#   · 왼쪽부터 순서대로: open(열기) → readline(한 줄 읽기) → strip(양끝 공백·줄바꿈 떼기)
#   · 점(.)으로 줄줄이 이어 쓰면 앞의 결과에 다음 일을 시키는 거야
#   · split(",") 은 쉼표마다 잘라 리스트로, [1:] 은 1번 칸부터 끝까지!
#   예) "  a,b,c\n".strip().split(",")  → ['a', 'b', 'c']
#   예) "a,b,c".split(",")[1:]  → ['b', 'c']
# ★자세한 설명: open(...) 은 파일 객체를 만들고, .readline() 은 줄바꿈까지 포함한 첫 줄(str)을, .strip() 은 앞뒤 공백·\n 을 뗀 새 str 을 돌려줘
#   with 없이 open 하면 파일이 언제 닫힐지 파이썬에 맡기는 거라, 짧은 스크립트에선 괜찮지만 큰 프로그램에선 with 를 쓰는 게 안전해
#   · encoding="utf-8" 은 BOM 을 떼지 않아서 첫 글자에 ﻿ 가 남을 수 있어 (바로 아래에서 확인하는 것)
#   · split(",") 은 따옴표 안의 쉼표도 그냥 잘라. 칸 안에 쉼표가 있는 csv 는 csv 모듈이나 pandas 로 읽어야 해
#   예) 'a,"b,c"'.split(",")  → ['a', '"b', 'c"']
head_die = open(DIE, encoding="utf-8").readline().strip()
head_cool = open(COOL, encoding="utf-8").readline().strip()
print("    다이캐스팅 열 이름:", head_die)
print("    유압쿨러   열 이름:", head_cool.split(",")[1:])
print()
print("[0-1] 첫 칸을 repr 로 다시 - 눈에 안 보이는 글자가 있는지")
# ★쉬운 설명: repr = 글자를 '속살까지' 보여주는 함수야. 숨은 글자 탐정~
#   · print 로는 안 보이는 글자가 repr 로 보면 '\ufeff' 처럼 드러나
#   · '\ufeff' 는 BOM 이라는, 파일 맨 앞에 몰래 붙는 표시야
#   · encoding="utf-8-sig" 로 읽으면 이 BOM 을 알아서 떼줘!
#   예) repr("\ufeffcycle")  → "'\\ufeffcycle'"
#   예) len("\ufeffcycle")  → 6
# ★자세한 설명: repr(x) 는 x 를 '파이썬 코드로 다시 쓸 수 있는 모양'의 글자로 바꿔 줘. 그래서 따옴표와 보이지 않는 글자(﻿, \t 등)가 다 드러나
#   print 는 str(x) 를 쓰기 때문에 BOM 이 '폭 0' 글자로 찍혀서 눈에 안 보여
#   · BOM 이 붙은 열 이름은 '﻿cycle' 이라 'cycle' 과 == 비교하면 False. 열 이름으로 찾을 때 실패하는 흔한 원인이야
#   · 이미 읽은 글자에서 떼려면 s.lstrip("﻿") 를 써도 돼
#   예) "﻿cycle".lstrip("﻿")  → 'cycle'
print("    다이캐스팅 첫 칸:", repr(head_die.split(",")[0]))
print("    유압쿨러   첫 칸:", repr(head_cool.split(",")[0]))

print()
print("[0-2] encoding='utf-8-sig' 로 읽으면")
head_fix = open(COOL, encoding="utf-8-sig").readline().strip()
print("    유압쿨러   첫 칸:", repr(head_fix.split(",")[0]))
print(
    "    글자 수 비교    :",
    len(head_cool.split(",")[0]),
    "->",
    len(head_fix.split(",")[0]),
)

# ====================================================
# 1. 센서를 따로 들면 변수가 네 개 - column_stack 으로 하나로
# ====================================================
# 02 단원에서는 파일 전체를 한 번에 읽어 (40,5)를 얻었습니다.
# 오늘은 일부러 반대로 시작합니다. 센서를 하나씩 따로 읽어 보겠습니다.
# 현장에서 실제로 이렇게 됩니다 - 센서마다 파일이 따로 오거나, 필요한 열만
# 하나씩 꺼내 쓰다가 변수가 다섯 개, 열 개로 늘어납니다.
#
# ★쉬운 설명: np.loadtxt = 숫자만 있는 표 파일을 NumPy 배열로 읽어와~
#   · NumPy 배열은 숫자를 한 줄(1차원)이나 표(2차원)로 담는 상자야
#   · usecols 에 숫자 하나만 주면 그 칸만 뽑아서 1차원 배열이 돼
#   · 번호는 0부터! usecols=1 은 두 번째 칸이야. 헷갈리기 쉬워~
# ★자세한 설명: usecols 에 정수 하나를 주면 그 열만 읽어서 (50,) 모양의 1차원 float64 배열을 돌려줘
#   다섯 줄이 각각 파일을 처음부터 끝까지 다시 읽어. 작은 파일은 괜찮지만, 크면 한 번에 읽은 뒤 [:, 번호] 로 나누는 게 빨라
#   · unpack=True 를 주면 열마다 따로 받을 수 있어: tick, ct = np.loadtxt(..., usecols=(0, 1), unpack=True)
#   · skiprows=1 을 빼먹으면 첫 줄의 글자(열 이름)를 float 로 못 바꿔서 ValueError
#   예) np.loadtxt(["1,2", "3,4"], delimiter=",", unpack=True).tolist()  → [[1.0, 3.0], [2.0, 4.0]]
tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
ct = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
cyl = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
clamp = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")
# ★ 위 다섯 줄은 같은 파일을 ★다섯 번 읽습니다. 손잡이를 하나씩 보면 -
#   np.loadtxt(DIE, ...)   "이 파일을 숫자 표로 읽어 줘"
#   delimiter=","          칸을 나누는 글자는 쉼표
#   skiprows=1             첫 줄(열 이름)은 숫자가 아니니 건너뛰어라
#   usecols=0              ★0번 칸만 읽어라   <- 줄마다 이 숫자만 다릅니다
#   encoding="utf-8-sig"   한글로 읽고, 맨 앞에 BOM 이 있으면 떼라
#   ★ usecols 가 0·1·2·3·4 로 바뀌는 게 전부입니다. 그래서 변수가 다섯 개가 됐어요.
#     파일을 다섯 번 읽는 건 낭비지만, "따로 들면 이렇게 된다" 를 보여 주는 자리입니다.
# ★쉬운 설명: [:3] 은 앞에서 3개, shape 는 배열의 모양이야!
#   · ct[:3] = 0, 1, 2번 값. 끝 번호 3은 포함 안 돼
#   · shape (50,) 는 "50개짜리 한 줄", ndim 은 차원 수(한 줄이면 1)
#   · shape 와 ndim 뒤에는 () 를 안 붙여. 함수가 아니라 '정보'거든~
#   예) np.array([5, 6, 7, 8])[:3].tolist()  → [5, 6, 7]
#   예) np.array([5, 6, 7, 8]).shape  → (4,)
# ★자세한 설명: ct[:3] 은 앞 3개를 담은 뷰(1차원 배열), ct.shape 은 튜플 (50,), ct.ndim 은 정수 1 이야
#   네 배열 모두 같은 파일에서 같은 줄 수로 읽었으니 shape 이 똑같아야 해. 이게 아래에서 합칠 수 있는 조건이야
#   · shape (50,) 과 (50, 1) 은 다른 모양이야. 앞은 1차원, 뒤는 열이 하나인 2차원
#   · 슬라이스 범위가 길이를 넘어도 에러 없이 있는 만큼만 나와
#   예) np.zeros((50, 1)).ndim  → 2
print("    사이클타임 앞 3개:", ct[:3], "/ shape", ct.shape)
print("    실린더압력 앞 3개:", cyl[:3], "/ shape", cyl.shape)
print("    주조압력   앞 3개:", inj[:3], "/ shape", inj.shape)
print("    형체력     앞 3개:", clamp[:3], "/ shape", clamp.shape)
print("    변수 4개 · 전부 1차원 · 각각 ndim", ct.ndim)

# 이 네 개를 하나로 합칩니다.
# column_stack = 1차원 배열 여러 개를 칸(열)으로 세워
# 2차원 배열 하나로 만드는 함수입니다. column이 "열"이고 stack이 "쌓기" 이름 그대로
# 괄호가 두 겹인 걸 조심하세요 - np.column_stack([a,b,c])
# 대괄호로 한 번 묶어서 "이 목록을 합쳐" 라고 해줘야 함.

print()
print("[1-1] column_stack 으로 네 개를 한 덩어리로")
# ★쉬운 설명: column_stack = 한 줄짜리들을 세로 기둥으로 세워 표 만들기!
#   · shape (50, 4) 는 50줄 4칸, size 는 전체 값 개수(50×4)
#   예) np.column_stack([[1, 2], [10, 20]]).tolist()  → [[1, 10], [2, 20]]
#   예) int(np.column_stack([[1, 2], [10, 20]]).size)  → 4
# ★자세한 설명: np.column_stack 은 1차원 배열들을 각각 '열'로 세워 옆으로 붙여서 (길이, 개수) 2차원 배열을 새로 만들어. 값은 복사돼
#   안에 든 배열들의 dtype 을 하나로 맞추고, 길이가 모두 같아야 해
#   · 리스트(대괄호)나 튜플로 묶어서 '하나의 인자'로 넘겨야 해. np.column_stack(ct, cyl) 처럼 따로 주면 TypeError
#   · names 리스트는 배열과 연결된 게 아니라 순서로만 짝지은 거야. 열 순서를 바꾸면 이름도 같이 바꿔 줘
#   예) np.column_stack([np.array([1, 2]), np.array([3.5, 4])]).dtype.name  → 'float64'
sensors = np.column_stack([ct, cyl, inj, clamp])
names = ["사이클타임", "실린더압력", "주조압력", "형체력"]
print("    shape:", sensors.shape, "/ ndim", sensors.ndim, "/ size", sensors.size)
print("    앞 3줄:")
print(sensors[:3])
print("    검산: 50 x 4 =", 50 * 4, "/ size", sensors.size)
# ★쉬운 설명: sensors[:, 0] = "모든 줄의 0번 칸" 을 꺼내는 거야~
#   · 대괄호 안은 [줄, 칸] 순서! 콜론(:) 하나만 쓰면 '전부'
#   · np.array_equal 은 두 배열이 모양도 값도 똑같으면 True
#   예) np.array([[1, 2], [3, 4]])[:, 0].tolist()  → [1, 3]
#   예) np.array_equal([1, 2], [1, 2])  → True
# ★자세한 설명: sensors[:, 0] 은 0번 열을 꺼낸 (50,) 배열이고, np.array_equal 은 모양과 모든 값이 같을 때만 파이썬 bool True 를 돌려줘
#   column_stack 은 값을 복사했기 때문에, 같은 값이지만 ct 와 sensors[:, 0] 은 메모리가 다른 별개 배열이야
#   · == 로 비교하면 칸마다 bool 배열이 나와서 if 에 바로 쓰면 ValueError. 전부 같은지는 array_equal 이나 (a == b).all() 로 봐
#   예) (np.array([1, 2]) == np.array([1, 2])).all()  → np.True_
print("    0번 열이 사이클타임과 같나:", np.array_equal(sensors[:, 0], ct))

# 합쳤으니 02단원의 axis 가 바로 쓸모가 생깁니다.
print()
print("[1-2] 덩어리가 되면 한 줄로 끝나는 일")
# ★쉬운 설명: axis=0 은 "세로로 내려가며" 계산해서 칸(열)마다 답 하나씩!
#   · 헷갈리면 이렇게 외워: axis=0 은 줄이 사라지고 칸만 남아
#   · axis 를 안 쓰면 전체 값을 몽땅 합쳐 답이 하나만 나와
#   예) np.array([[1, 10], [3, 30]]).mean(axis=0).tolist()  → [2.0, 20.0]
#   예) np.array([[1, 10], [3, 30]]).max(axis=0).tolist()  → [3, 30]
# ★자세한 설명: mean(axis=0)·max(axis=0) 은 (50, 4) 에서 0번 축(줄 50개)을 훑어 없애고, 열마다 결과 하나씩 (4,) 배열을 돌려줘
#   같은 방식으로 sum·min·std 도 axis 를 받아. 열 순서는 sensors 의 열 순서 그대로야
#   · 열마다 단위가 달라도 axis=0 계산은 열 안에서만 일어나서 섞이지 않아. axis=1 은 단위를 섞으니 조심
#   · 위치(몇 번째 줄인지)가 필요하면 argmax(axis=0) 을 써
#   예) np.array([[1, 10], [3, 5]]).argmax(axis=0).tolist()  → [1, 0]
print("    열별 평균:", sensors.mean(axis=0))
print("    열별 최대:", sensors.max(axis=0))
# ★쉬운 설명: % 포맷 = 글자 속 빈칸에 값을 차례로 끼워 넣는 옛날 방식이야~
#   · %s 글자, %d 정수, %f 소수. 뒤의 % (값1, 값2, ...) 가 순서대로 들어가
#   · %-10s 는 10칸 확보하고 왼쪽 정렬, %9.2f 는 9칸에 소수 2자리
#   · range(4) 는 0, 1, 2, 3 이야
#   예) "%.2f" % 3.14159  → '3.14'
#   예) "%-4s|" % "ab"  → 'ab  |'
# ★자세한 설명: "형식 % 값" 은 왼쪽 글자의 %s·%d·%f 자리를 오른쪽 튜플 값으로 차례로 채운 새 str 을 돌려줘. 값이 여러 개면 꼭 튜플로 줘
#   %9.2f 의 9 는 전체 폭, .2 는 소수 자릿수, - 는 왼쪽 정렬이야. f-string 의 {:<10} {:9.2f} 와 같은 뜻이야
#   · 자리 수와 값 개수가 다르면 TypeError (not enough arguments / not all arguments converted)
#   · 글자에 % 기호 자체를 찍으려면 %% 로 써야 해
#   예) "%d%%" % 50  → '50%'
#   예) "%-10s|%9.2f" % ("ab", 3.14159)  → 'ab        |     3.14'
for i in range(4):
    print(
        "      %-10s 평균 %9.2f / 최대 %7.1f"
        % (names[i], sensors[:, i].mean(), sensors[:, i].max())
    )


# =================================================
# 2. 쌓는 방향 세 가지 - column_stack vstack hstack
# =================================================
# 합치는 함수가 세 개 있습니다. 이름이 비슷해서 자주 헷갈립니다.
# 작은 배열로 먼저 눈에 익히고 센서로 갑니다.
# vstack = 위아래로 쌓기. 줄이 늘어납니다.
# hstack = 좌우로 이어 붙이기
# * 1차원 배열끼리 hstack 하면 2차원이 안 됩니다. 한줄로 길어져요.

print("=" * 60)
print("[2] 쌓는 방향이 세 가지")

a = np.array([1.0, 2.0, 3.0])
b = np.array([10.0, 20.0, 30.0])
print("    a:", a, "/ b:", b)
# ★쉬운 설명: 같은 재료도 쌓는 방향에 따라 모양이 달라져!
#   · column_stack → 세로 기둥 (3, 2) / vstack → 위아래 (2, 3) / hstack → 옆으로 (6,)
#   · v 는 vertical(세로 방향), h 는 horizontal(가로 방향)
#   예) np.vstack([[1, 2], [3, 4]]).tolist()  → [[1, 2], [3, 4]]
#   예) np.hstack([[1, 2], [3, 4]]).tolist()  → [1, 2, 3, 4]
# ★자세한 설명: 세 함수 모두 새 배열을 만들고, 1차원 두 개를 넣었을 때 결과 모양만 달라. column_stack 은 (n, 2), vstack 은 (2, n), hstack 은 (2n,)
#   vstack 은 1차원 배열을 (1, n) 으로 본 뒤 위아래로, hstack 은 1차원이면 그냥 이어 붙여
#   · 더 일반적인 건 np.concatenate(배열들, axis=...) 와 np.stack(배열들, axis=...) 야. stack 은 새 축을 만들어
#   · vstack 은 열 수가, column_stack 은 행 수가 같아야 해. 안 맞으면 ValueError
#   예) np.stack([[1, 2], [3, 4]], axis=1).tolist()  → [[1, 3], [2, 4]]
print("    np.column_stack([a, b]) -> shape", np.column_stack([a, b]).shape)
print(np.column_stack([a, b]))
print("    np.vstack([a, b])       -> shape", np.vstack([a, b]).shape)
print(np.vstack([a, b]))
print("    np.hstack([a, b])       -> shape", np.hstack([a, b]).shape)
print(np.hstack([a, b]))

print()
print("[2-1] 그래서 센서 네 개를 vstack 하면")
stacked = np.vstack([ct, cyl, inj, clamp])
print("    vstack  shape:", stacked.shape, "<- 센서가 '줄' 이 됐습니다")
print("    column_stack shape:", sensors.shape, "<- 센서가 '칸' 입니다")
print("    vstack 한 것의 열별 평균 개수:", stacked.mean(axis=0).shape)
print("    앞 3개 값:", stacked.mean(axis=0)[:3])
# ★쉬운 설명: .T = 표의 줄과 칸을 맞바꾸기(전치)야~
#   · (4, 50) 짜리가 (50, 4) 가 돼
#   · 뒤에 () 없이 .T 만 써!
#   예) np.array([[1, 2, 3], [4, 5, 6]]).T.tolist()  → [[1, 4], [2, 5], [3, 6]]
# ★자세한 설명: .T 는 축 순서를 뒤집은 '뷰'를 돌려줘서 값을 복사하지 않아. (4, 50) 이면 (50, 4) 가 되고, [i, j] 값이 [j, i] 로 가
#   그래서 vstack 결과에 .T 를 붙이면 column_stack 결과와 같아져
#   · 1차원 배열 (50,) 에 .T 를 해도 그대로 (50,) 이야. 열 벡터를 만들려면 reshape(-1, 1) 을 써
#   · 뷰라서 결과 칸을 고치면 원본도 바뀌어
#   예) np.zeros(3).T.shape  → (3,)
print("    옮겨 심기(.T) 로도 같아지나:", np.array_equal(stacked.T, sensors))

# ==========================================
# 3. 길이가 안 맞으면 터집니다.
# ==========================================
# 합치기는 "개수가 똑같을 때만" 됩니다. 센서 하나가 한 줄 덜 기록됐다고 해 봅시다.
# 현장에서 자주 있는 일입니다 - 어떤 센서가 마지막 사이클에 신호를 못 보냈거나,
# 파일을 자를 때 한 줄이 잘렸거나.

print("=" * 60)
print("[3] 길이가 안 맞으면")

short = cyl[:49]  # 실린더압력에서 마지막 한 개를 뺀 것
print("    ct 길이", ct.size, "/ short 길이", short.size)
# ★쉬운 설명: try / except = "일단 해보고, 에러 나면 여기서 받아줄게!"
#   · except ValueError as e: ValueError 가 나면 그 내용을 e 에 담아
#   · type(e).__name__ 은 에러 종류의 이름이야
#   · 덕분에 에러가 나도 프로그램이 멈추지 않고 다음 줄로 가~
#   · 적어둔 종류가 아닌 에러는 못 받아. 그냥 멈춰!
#   예) type(ValueError("x")).__name__  → 'ValueError'
# ★자세한 설명: try 블록에서 ValueError 가 나면 그 줄의 나머지는 실행되지 않고 except 블록으로 넘어가. 그 뒤엔 다음 try 로 이어져
#   np.column_stack([ct, short]) 는 길이 50 과 49 를 같은 행 수로 맞출 수 없어서 ValueError 를 내
#   · 에러 메시지에는 어느 축(dimension)에서 크기가 안 맞는지 숫자가 나와. 메시지를 읽으면 원인을 바로 찾을 수 있어
#   · 실제 데이터에선 에러를 숨기기 전에 len() 으로 길이부터 비교해 보는 게 좋아
#   예) len(np.zeros(50)) == len(np.zeros(49))  → False
try:
    np.column_stack([ct, short])
except ValueError as e:
    print("    column_stack:", type(e).__name__, "-", e)
try:
    np.vstack([ct, short])
except ValueError as e:
    print("    vstack      :", type(e).__name__, "-", e)
print("    hstack      :", np.hstack([ct, short]).shape, "<- 이건 오류가 안 납니다")


# =============================================================
# 4. 빈칸이 있는 파일 - loadtxt는 멈추고 genfromtxt 는 nan을 넣습니다.
# =============================================================
# 02단원 7에서 "빈 칸이 있으면 이렇게 된다"를 말로만 했습니다.
# 오늘 그 파일이 있음. 유압쿨러에는 빈 칸이 6개 있습니다.

# 결측 = 값이 비어 있는 것. 센서가 신호를 못 보냈거나,
# 기록이 누락됐거나, 사람이 안 적었거나. 이유는 여러 가지입니다.
# 영어로는 미싱 벨류
#
# nan = Not a Number. "숫자가 아님" 이라는 뜻의 값입니다.
# nan -> 0이 아님, 빈 문자열도 아님, "여기 값이 없다"를 숫자 자리에 넣어 두는 표시.
# 소수 배열에만 들어갈 수 있습니다.
print("=" * 60)
print("[4] 빈 칸이 있는 파일을 읽으면")

try:
    np.loadtxt(COOL, delimiter=",", skiprows=1, encoding="utf-8-sig")
except ValueError as e:
    print("    loadtxt    :", type(e).__name__, "-", e)
# genfromtxt = loadtxt 의 형. 빈 칸을 만나면 멈추지 않고
#           그 자리에 nan 을 넣고 계속 읽습니다.
#           ★ 손잡이 이름이 다릅니다 - loadtxt 는 skiprows, genfromtxt 는 skip_header 입니다.
#             같은 일(첫 줄 건너뛰기)인데 이름이 달라요. 외우지 말고 틀리면 고치면 됩니다.
# ★쉬운 설명: genfromtxt = 빈칸이 있어도 nan 으로 채우며 읽어주는 착한 친구~
#   · 결과는 (50, 6) 표. 아래에서 cool[:, 0], cool[:, 1] … 로 칸마다 이름표를 붙여
#   · 용어: nan = "여기 값 없음" 표시. 0 이랑은 완전 달라!
# ★자세한 설명: genfromtxt 는 skip_header(loadtxt 의 skiprows 에 해당)만큼 건너뛰고, 빈 칸·못 읽는 칸을 nan 으로 채운 float64 2차원 배열을 돌려줘
#   cool[:, 0] 같은 열 꺼내기는 뷰라서 cycle·oil 등은 cool 과 같은 메모리를 봐. cool 을 고치면 같이 바뀌어
#   · filling_values=0 처럼 주면 nan 대신 다른 값으로 채울 수 있어. 하지만 0 으로 채우면 평균이 틀어지니 신중히
#   · 열 이름까지 같이 쓰고 싶으면 names=True 옵션이 있지만, 이런 표는 보통 pandas 가 더 편해
#   예) np.genfromtxt(["1,,3"], delimiter=",", filling_values=0).tolist()  → [1.0, 0.0, 3.0]
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("    genfromtxt : shape", cool.shape, "/ 읽기 성공")
cycle = cool[:, 0]
oil = cool[:, 1]
vib = cool[:, 2]
eff = cool[:, 3]
power = cool[:, 4]
status = cool[:, 5]
print("    vibration 앞 8개:", vib[:8])
# ★쉬운 설명: isnan 결과를 sum 하면 nan 이 몇 개인지 세어져!
#   · True 는 1, False 는 0 으로 더해지거든. 개수 셀 때 최고의 꿀팁 히히
#   · axis=0 을 주면 열마다 따로 세
#   예) int(np.isnan([1.0, np.nan, np.nan]).sum())  → 2
#   예) np.isnan([[1.0, np.nan], [2.0, np.nan]]).sum(axis=0).tolist()  → [0, 2]
# ★자세한 설명: np.isnan(cool) 은 같은 모양 (50, 6) 의 bool 배열을 만들고, .sum() 은 전체 True 개수(정수 하나)를, .sum(axis=0) 은 열마다 개수 (6,) 를 돌려줘
#   isnan 은 소수 배열에만 돼. 글자 배열에 쓰면 TypeError
#   · nan 이 있는 '줄'을 찾으려면 np.isnan(cool).any(axis=1) 로 줄마다 하나라도 nan 인지 봐
#   · 비율이 궁금하면 .mean(axis=0) 을 쓰면 열별 결측 비율이 바로 나와
#   예) np.isnan(np.array([[1.0, np.nan], [2.0, 3.0]])).any(axis=1).tolist()  → [True, False]
print("    nan 총 개수:", np.isnan(cool).sum())
print("    열별 nan 개수:", np.isnan(cool).sum(axis=0))


# =================================================
# 5. nan 함정 둘 - 평균이 nan 이 되고, == 로는 못 찻습니다.
# =================================================
# 결측이 6개 있다는 걸 알았습니다. 44개는 멀쩡한 값입니다.
# 그럼 평균을 내면 44개의 평균이 나올 것 같습니다. 그렇게 되는지 봅시다.
print("=" * 60)
print("[5] 함정 둘 - nan 이 섞인 배열")

print("    vib.mean() :", vib.mean())
print("    vib.max()  :", vib.max())
print("    vib.sum()  :", vib.sum())
print("    vib.std()  :", vib.std())
print("    오류는 안 났습니다. 프로그램이 멀쩡히 돌았어요.")

# 그럼 nan 을 찾아서 빼면 되겠습니다. 02단원 10번의 불리언 인덱싱을 써 봅니다.
print()
print("[5-1] 그럼 nan 을 찾아 빼면 되겠네 - == 로 찾아보기")
# ★쉬운 설명: nan 은 자기 자신과도 "안 같아". 그래서 == 로는 못 찾아!
#   · (vib == np.nan) 은 전부 False 라서 합이 0 이 돼
#   · 초보 때 진짜 많이 하는 실수야. nan 찾기는 무조건 np.isnan!
#   예) np.nan == np.nan  → False
#   예) (np.array([1.0, np.nan]) == np.nan).tolist()  → [False, False]
# ★자세한 설명: IEEE 754 소수 규칙에서 nan 은 어떤 값과 비교해도 == 는 False, != 는 True 야. 자기 자신과 비교해도 마찬가지
#   그래서 vib == np.nan 은 모든 칸이 False 인 bool 배열이고, sum 하면 0 이야. 에러가 안 나서 더 위험해
#   · 파이썬 리스트의 in 은 '같은 객체'면 먼저 True 로 봐서, np.nan in [np.nan] 은 True 가 나와. 헷갈리지 말기
#   · 파이썬 값 하나는 math.isnan, 배열은 np.isnan 을 써
#   예) np.nan in [np.nan]  → True
print("    (vib == np.nan).sum() :", (vib == np.nan).sum())
print("    np.nan == np.nan      :", np.nan == np.nan)
print("    np.nan != np.nan      :", np.nan != np.nan)

# isnan = "이거 nan 이야?"를 값마다 물어보는 함수.
# 결과는 True/False 배열입니다.
print()
print("[5-2] np.isnan 으로 찾기")
print("    np.isnan(vib).sum()   :", np.isnan(vib).sum())
# ★쉬운 설명: 불리언 인덱싱 = True 인 자리의 값만 골라내기야~
#   · np.isnan(vib) 가 True 인 자리의 cycle 값을 뽑아 "언제 비었나" 를 알아내
#   · .astype(int) 는 정수로 바꾸기 (6.0 → 6)
#   · 두 배열의 길이가 같아야 짝이 맞아!
#   예) np.array([1.0, 2.0, 3.0])[np.array([False, True, True])].astype(int).tolist()  → [2, 3]
# ★자세한 설명: np.isnan(vib) 로 만든 bool 배열을 cycle 에 넣으면, 같은 위치의 cycle 값만 담긴 새 1차원 배열이 나와. 두 배열이 같은 줄 순서라서 가능한 거야
#   .astype(int) 는 float 를 0 쪽으로 버림해서 정수 배열 복사본을 돌려줘. 6.0 이 6 으로 보이는 이유야
#   · 마스크 길이가 cycle 길이와 다르면 IndexError (boolean index did not match)
#   · nan 인 값 자체를 astype(int) 하면 이상한 큰 음수 같은 값이 나오니, nan 은 고른 뒤가 아니라 고르기 전에 걸러야 해
#   예) np.array([1.9, -1.9]).astype(int).tolist()  → [1, -1]
print("    빈 칸이 난 시점       :", cycle[np.isnan(vib)].astype(int))


print()
print("[5-3] 조건으로 고를 때도 nan 은 조용히 빠집니다")
print("    (vib <  0.6).sum() :", (vib < 0.6).sum())
print("    (vib >= 0.6).sum() :", (vib >= 0.6).sum())
print("    두 개를 더하면     :", (vib < 0.6).sum() + (vib >= 0.6).sum(), "/ 전체 50")


# ==================================================
# 6. nanmean 으로 피하기 - 다만 몇 개로 나눈 평균인지 보세요.
# =================================================
# nan을 건너뛰고 재 주는 짝 함수들이 있습니다. 이름 앞에 nan을 붙이면 됩니다.
#
# nanmean = nan을 빼고 낸 평균
# nanstd = nan을 빼고 낸 표준편차
# nansum = nan을 빼고 낸 합. -> nan을 0처럼 취급합니다.

print("=" * 60)
print("[6] nan 을 건너뛰고 재는 함수들")

# ★쉬운 설명: 이름 앞에 nan 이 붙은 함수는 빈칸을 빼고 계산해줘!
#   · "%.4f" % 값 은 소수 4자리로 보여주기
#   · vib.nanmean() 은 없어. np.nanmean(vib) 처럼 써야 해. 자주 틀려~
#   예) float(np.nanmean([1.0, np.nan, 3.0]))  → 2.0
#   예) float(np.nansum([1.0, np.nan, 3.0]))  → 4.0
# ★자세한 설명: nanmean·nanstd·nansum·nanmin·nanmax 는 nan 을 빼고 남은 값만으로 계산해. vib.mean() 은 nan 이 하나라도 있으면 nan 을 돌려줘
#   nanmean 의 분모는 'nan 이 아닌 값의 개수'야. nansum 은 nan 을 0 으로 보고 더해
#   · 모두 nan 인 배열에 nanmean 을 쓰면 nan 과 RuntimeWarning (Mean of empty slice) 이 나
#   · nanstd 도 기본 ddof=0 이야. 표본 표준편차가 필요하면 ddof=1 을 줘
#   예) float(np.nansum([np.nan, np.nan]))  → 0.0
#   예) float(np.nanstd([1.0, np.nan, 3.0]))  → 1.0
print("    vib.mean()        :", vib.mean())
print("    np.nanmean(vib)   : %.4f" % np.nanmean(vib))
print("    np.nanstd(vib)    : %.4f" % np.nanstd(vib))
print("    np.nansum(vib)    : %.3f" % np.nansum(vib))
print("    np.nanmin/nanmax  : %.2f / %.2f" % (np.nanmin(vib), np.nanmax(vib)))

# nanmean 이 "몇 개로 나눈 평균" 인지 직접 확인합니다.
print()
print("[6-1] 몇 개로 나눈 평균인가")
# ★쉬운 설명: ~ 는 True 와 False 를 홀라당 뒤집는 기호야!
#   · np.isnan 은 "비었니?", ~np.isnan 은 "값 있니?"
#   · 괄호로 먼저 감싼 다음 .sum() 해야 해. 괄호 위치 중요!
#   예) (~np.array([True, False])).tolist()  → [False, True]
#   예) int((~np.isnan([1.0, np.nan, 3.0])).sum())  → 2
# ★자세한 설명: ~ 는 bool 배열의 True/False 를 칸마다 뒤집은 새 배열을 돌려주고, 그걸 sum 하면 nan 이 아닌 값의 개수가 돼
#   ~np.isnan(vib).sum() 처럼 괄호 없이 쓰면 sum(정수) 에 ~ 가 붙어서 '-(개수+1)' 이라는 엉뚱한 정수가 나와. 에러가 안 나서 놓치기 쉬워
#   · 같은 개수는 np.count_nonzero(~np.isnan(vib)) 나 vib.size - np.isnan(vib).sum() 으로도 구할 수 있어
#   예) ~np.int64(2)  → np.int64(-3)
#   예) np.count_nonzero(~np.isnan([1.0, np.nan, 3.0]))  → 2
alive = (~np.isnan(vib)).sum()  # ~ 는 "뒤집기". nan 이 아닌 것의 개수


print("    성한 값의 개수      :", alive, "/ 전체", vib.size)
print("    nansum / 성한 개수  : %.4f" % (np.nansum(vib) / alive))
print("    nansum / 전체 50    : %.4f" % (np.nansum(vib) / 50))
print("    위 둘 중 nanmean 과 같은 것은 첫 번째입니다")

print()
print("[6-2] 열 전체를 한 번에 - axis 는 02단원 그대로")
print("    cool.mean(axis=0)      :", cool.mean(axis=0))
print("    np.nanmean(cool, axis=0):", np.nanmean(cool, axis=0))


# =====================================================================
# 실습 ① - 진동과 냉각효율을 묶고 결측을 세기
# =====================================================================
# [문제]
#   0번~6번에서 배운 것만 씁니다. 이상 탐지는 아직 안 합니다.
#     ① 유압쿨러의 vibration(2번 열)과 cooling_efficiency(3번 열)를
#        column_stack 으로 묶어 shape 와 ndim 을 찍으세요.
#     ② 묶은 배열의 ★열별 결측 개수를 세세요.
#     ③ 결측이 난 시점(cycle 값)을 찍으세요.
#     ④ 그냥 mean(axis=0) 과 np.nanmean(axis=0) 을 나란히 찍어 비교하세요.
#        표준편차도 np.nanstd 로 같이 찍으세요.
#     ⑤ 진동의 결측을 그 열의 nanmean 으로 채우고, 채운 뒤 평균과 표준편차가
#        채우기 전과 어떻게 다른지 보세요.

# [예상 결과]
cooler = np.genfromtxt(COOL, skip_header=1, delimiter=",", encoding="utf-8-sig")
#   ① shape (50, 2) / ndim 2
print("-------실습1------")
col_2 = cooler[:, 2]
col_3 = cooler[:, 3]
col_s = np.column_stack([col_2, col_3])
print("합친것의 크기:", col_s.shape, "합친것의 차원:", col_s.ndim)
#   ② [6 0]          <- 진동에만 6개
print("vibration 열 결측 개수:", (np.isnan(col_s[:, 0])).sum())
print("efficiency 열 결측 개수:", (np.isnan(col_s[:, 1])).sum())
#   ③ [ 6 13 20 27 34 41]
print(cycle[np.isnan(col_s[:, 0])].astype(int))
#   ④ 그냥 mean -> [ nan 44.7]  ·  nanmean -> 0.5660 / 44.7038
# ★쉬운 설명: [ A, B ] 로 두 열의 평균을 리스트에 나란히 담아 찍는 거야~
#   · nan 이 하나라도 섞인 열은 mean 이 nan 이 돼
#   · round(값, 2) 는 소수 둘째 자리까지 반올림
#   예) round(3.14159, 2)  → 3.14
# ★자세한 설명: col_s[:, 0].mean() 은 nan 이 섞이면 nan, np.nanmean 은 nan 을 빼고 계산해. 두 줄을 나란히 찍어 차이를 보는 거야
#   리스트 [A, B] 안의 값은 np.float64 라서 NumPy 2 에서는 [np.float64(nan), ...] 처럼 찍혀
#   · round(np.float64, 2) 는 np.float64 를 돌려줘. 보기용이면 f"{값:.2f}" 가 더 깔끔해
#   · round 는 짝수 쪽 반올림이라 2.675 같은 값은 소수 표현 오차까지 겹쳐 2.67 이 나올 수 있어
#   예) round(2.675, 2)  → 2.67
print([col_s[:, 0].mean(), col_s[:, 1].mean()])
print(round(np.nanmean(col_s[:, 0]), 2), np.nanmean(col_s[:, 1]))
#   ⑤ 채운 뒤 평균 0.5660(같음) / 표준편차 0.1101(줄었음)
print("--------실습5-------")
# ★쉬운 설명: np.where(조건, 참일 때, 거짓일 때) = 자리마다 골라 담기!
#   · 여기선 "비었으면 평균을 넣고, 아니면 원래 값 그대로"
#   · vib 원본은 안 바뀌고 새 배열 filled 가 생겨
#   · 평균값을 채우면 평균은 그대로인데 흩어짐(std)은 줄어들어~
#   예) np.where(np.isnan([1.0, np.nan, 3.0]), 2.0, [1.0, np.nan, 3.0]).tolist()  → [1.0, 2.0, 3.0]
# ★자세한 설명: np.where(조건, A, B) 는 조건 배열 모양에 맞춰 A·B 를 브로드캐스팅한 뒤, True 자리엔 A, False 자리엔 B 를 담은 새 배열을 돌려줘
#   여기서 A 는 숫자 하나(nanmean), B 는 vib 배열이라 nan 자리만 평균으로 바뀌어
#   · 평균으로 채우면 평균은 그대로지만, 평균과 똑같은 값이 늘어나서 std 가 작아져. 흩어짐을 실제보다 작게 보이게 하니 보고할 때 밝혀 줘
#   · 원본을 직접 바꾸려면 vib[np.isnan(vib)] = 값 처럼 대입하면 돼 (원본이 바뀌니 조심)
#   예) np.where(np.array([True, False]), 0, np.array([5, 6])).tolist()  → [0, 6]
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print(filled.mean(), filled.std())
print("채우기 전 표준편차:", np.nanstd(col_s[:, 0]))


# print("=" * 60)
# print("[실습 1] 진동과 냉각효율을 한 덩어리로 묶고 결측을 세기")
# pair = np.column_stack([vib, eff])  # 1 묶기
# print(pair, "뭐니")
# print(pair.shape, pair.ndim)

# # 실습 2
# print("열별 결측 개수:", np.isnan(pair).sum(axis=0))

# # 실습3
# print("결측이 난 시점", cycle[np.isnan(pair[:, 0])].astype(int))

# # 실습4
# print("그냥 mean", pair.mean(axis=0))
# print("nanmean", np.nanmean(pair, axis=0))
# print("nanstd", np.nanstd(pair, axis=0))

# # 실습5
# filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
# print(filled.mean(), filled.std())
# print(np.nanmean(vib), np.nanstd(vib))


# ===========================================================
# 7. 센서마다 자가 다릅니다 - 그대로 비교하면 진동은 영원히 안 걸립니다.
# ===========================================================
# 유압쿨러에는 센서가 네 개 있습니다. 각각 어떤 범위의 값을 갖는지 먼저 봅니다.
# 재기 전에 크기부터 봅니다.
print("=" * 60)
print("[7] 센서마다 자가 다릅니다")

cols = [oil, vib, eff, power]
labels = ["oil_temperature", "vibration", "cooling_efficiency", "cooling_power"]
print("    센서별 범위와 평균")
for i in range(4):
    print(
        "      %-19s %7.2f ~ %7.2f   평균 %7.3f"
        % (labels[i], np.nanmin(cols[i]), np.nanmax(cols[i]), np.nanmean(cols[i]))
    )

print()
print("[7-1] '평균에서 2 이상 떨어지면 이상' 이라는 규칙을 그대로 적용하면")
for i in range(4):
    # ★쉬운 설명: "평균에서 2 넘게 떨어진 값" 이 몇 개인지 세는 한 줄이야~
    #   · 안쪽부터: 값 - 평균 → np.abs(절댓값) → > 2 (True/False) → sum(개수)
    #   · 절댓값을 쓰는 이유: 위로 튀든 아래로 튀든 똑같이 '거리' 로 보려고!
    #   예) np.abs(np.array([-3, 1, 4])).tolist()  → [3, 1, 4]
    #   예) int((np.abs(np.array([1, 5, 9]) - 5) > 2).sum())  → 2
    # ★자세한 설명: cols[i] - np.nanmean(cols[i]) 은 브로드캐스팅으로 칸마다 빼고, np.abs 로 거리 배열, > 2 로 bool 배열, .sum() 으로 개수를 세
    #   여기 기준 2 는 '원래 단위로 2'야. 표준편차로 나눈 z 가 아니라서 열마다 의미가 달라 (온도 2도와 진동 2 는 다른 크기)
    #   · nan 은 nan > 2 가 False 라서 개수에서 조용히 빠져
    #   · 열마다 공정하게 비교하려면 표준화(아래 8번)한 뒤 같은 기준을 써야 해
    #   예) bool(np.nan > 2)  → False
    far = (np.abs(cols[i] - np.nanmean(cols[i])) > 2).sum()
    print("      %-19s 2 이상 떨어진 값 %2d 개" % (labels[i], far))

print()
print("[7-2] 그런데 실제로 고장난 시점은")
# ★쉬운 설명: status == 1 인 자리(고장 난 시점)만 골라보는 거야!
#   · == 는 "같니?" 묻기, = 는 "넣어라". 헷갈리면 안 돼~
#   · 같은 조건으로 cycle 도 vib 도 골라낼 수 있어
#   예) np.array([10, 20, 30])[np.array([0, 1, 1]) == 1].tolist()  → [20, 30]
# ★자세한 설명: status == 1 은 bool 마스크를 만들고, 같은 마스크로 cycle·vib 처럼 행 순서가 같은 다른 배열에서도 값을 골라
#   vib[status == 1].mean() 은 고른 값의 평균, np.nanmean(vib[:45]) 는 앞 45개 중 nan 을 뺀 평균이고, 그 비율을 %.2f 로 찍어
#   · status 가 소수 배열이면 1.0 == 1 도 True 라서 문제없어. 다만 0.9999 같은 값은 안 잡혀
#   · 고른 값에 nan 이 섞여 있으면 .mean() 결과가 nan 이 되니, 필요하면 np.nanmean 으로 바꿔
#   예) np.array([1.0]) == 1  → array([ True])
print("    status 가 1 인 시점:", cycle[status == 1].astype(int))
print("    그때 진동        :", vib[status == 1])
print("    평소 진동(앞 5개):", vib[:5])
print(
    "    평소의 몇 배인가 : %.2f 배" % (vib[status == 1].mean() / np.nanmean(vib[:45]))
)


# ===================================
# 8. 자를 통일하는 두 방법 - 정규화와 표준화
# ===================================
# 정규화 = 값을 0과 1 사이로 옮기는 것.
# 표준화 = 평균을 0, 표준편차를 1이 되게 옮기는 것.
# 표준편차 = 값들이 평균에서 평균적으로 얼마나 떨어져 있나를 하나의 숫자로 나타낸 것.
# 크면 흩어져 있고, 작으면 모여 있습니다.
print("=" * 60)
print("[8] 자를 통일하는 두 가지 방법")

print("[8-1] 정규화 - 가장 작은 값을 0, 가장 큰 값을 1 로")
# ★쉬운 설명: 정규화 = 제일 작은 값은 0, 제일 큰 값은 1 로 자를 다시 긋기~
#   · 식: (값 - 최소) / (최대 - 최소)
#   · 괄호를 빼먹으면 나눗셈이 먼저 계산돼서 엉뚱한 값이 나와!
#   · 브로드캐스팅 = 값 하나를 배열의 모든 칸에 알아서 적용해 주는 것
#   예) ((np.array([10, 20, 30]) - 10) / (30 - 10)).tolist()  → [0.0, 0.5, 1.0]
# ★자세한 설명: oil.min()·oil.max() 는 숫자 하나씩이고, 브로드캐스팅으로 50칸 모두에 같은 계산을 해서 0~1 사이 float 배열 scaled 를 만들어
#   최솟값 자리는 정확히 0.0, 최댓값 자리는 정확히 1.0 이 돼
#   · oil 에 nan 이 있으면 min·max 가 nan 이 돼서 결과 전체가 nan. 그때는 np.nanmin·np.nanmax 를 써
#   · scikit-learn 의 MinMaxScaler 가 같은 계산이야
#   예) float(np.min(np.array([1.0, np.nan])))  → nan
scaled = (oil - oil.min()) / (oil.max() - oil.min())
# ★ 이 한 줄에 네 가지가 겹쳐 있습니다. ★안쪽부터 떼어 보세요 -
#   oil.min()                50개 중 가장 낮은 온도
#   oil.max() - oil.min()    가장 높은 온도와 가장 낮은 온도의 ★차이(자의 전체 길이)
#   oil - oil.min()          모든 값에서 최솟값을 뺍니다 -> 가장 낮은 값이 0 이 됩니다
#   (위) / (아래)             그걸 자의 전체 길이로 나눕니다 -> 가장 높은 값이 1 이 됩니다
#   ★ 가운데 두 줄이 02단원의 브로드캐스팅입니다. 값 하나(최솟값)를 50개 전부에서
print("    oil 원본 앞 5개  :", oil[:5])
print("    정규화 앞 5개    :", scaled[:5])
# ★쉬운 설명: tuple(...) 로 바꿔서 % 빈칸 5개에 값 5개를 한 번에 넣는 거야!
#   · % 는 여러 값을 튜플로 받아야 해. 배열을 그대로 넣으면 에러~
#   · [-4:] 는 "뒤에서 4개"
#   예) "%d-%d" % tuple([1, 2])  → '1-2'
#   예) np.array([1, 2, 3, 4, 5])[-4:].tolist()  → [2, 3, 4, 5]
# ★자세한 설명: % 포맷은 값 여러 개를 '튜플'로만 받아서, tuple(배열) 로 배열을 튜플로 바꿔 5자리에 하나씩 넣어. 개수가 정확히 5개여야 해
#   배열을 그대로 주면 튜플이 아니라 '값 하나'로 취급돼서 TypeError 가 나
#   · scaled[-4:] 는 마지막 4개 뷰, (scaled[:45] < 0.05).sum() 은 앞 45개 중 0.05 미만 개수야
#   · f-string 에서는 " ".join(f"{v:.4f}" for v in scaled[:5]) 처럼 쓰면 개수와 상관없이 돼
#   예) " ".join(f"{v:.1f}" for v in np.array([0.25, 1.0]))  → '0.2 1.0'
print("    소수점 4자리로   : %.4f %.4f %.4f %.4f %.4f" % tuple(scaled[:5]))
print("    정규화 뒤 4개    :", scaled[-4:])
print("    최솟값 / 최댓값  :", scaled.min(), "/", scaled.max())
print("    0.05 아래로 뭉친 개수:", (scaled[:45] < 0.05).sum(), "/ 앞 45개")
print()
print("[8-1-1] 새 측정값이 들어오면 - 정규화의 약점")
newval = 62.0
print("    새로 들어온 oil 값: %.1f (지금까지의 최대는 %.1f)" % (newval, oil.max()))
print(
    "    같은 자로 정규화  : %.4f  <- 1 을 넘었습니다"
    % ((newval - oil.min()) / (oil.max() - oil.min()))
)
# ★쉬운 설명: np.clip(값, 아래, 위) = 범위를 벗어난 값을 끝선에 딱 붙여줘~
#   · 1.3 은 1 로, -0.2 는 0 으로 눌러 담아
#   · 주의: 얼마나 크게 벗어났는지는 사라져 버려!
#   예) np.clip([-0.2, 0.5, 1.3], 0, 1).tolist()  → [0.0, 0.5, 1.0]
# ★자세한 설명: np.clip(값, 아래, 위) 는 아래보다 작으면 아래로, 위보다 크면 위로 바꾼 값을 돌려줘. 배열이면 칸마다, 숫자 하나면 숫자 하나로
#   원래 값이 범위를 얼마나 벗어났는지는 사라지니까, 범위 밖 값이 왜 생겼는지 따로 기록해 두는 게 좋아
#   · 아래·위 한쪽만 자르고 싶으면 다른 쪽에 None 을 줘
#   · 배열 메서드로 x.clip(0, 1) 도 같은 결과야
#   예) np.clip(np.array([-5, 5]), 0, None).tolist()  → [0, 5]
print(
    "    np.clip 으로 묶으면: %.4f"
    % np.clip((newval - oil.min()) / (oil.max() - oil.min()), 0, 1)
)

print()
print("[8-2] 표준화 - 평균을 0, 표준편차를 1 로")
# ★쉬운 설명: 표준화 = "평균에서 표준편차 몇 개만큼 떨어졌나" 로 바꾸기!
#   · 식: (값 - 평균) / 표준편차. 이 결과를 Z-score 라고 불러
#   · 평균인 값은 0, 위면 +, 아래면 - 가 나와
#   · 단위가 사라져서 온도랑 진동도 나란히 비교할 수 있어 히히
#   예) ((np.array([1.0, 3.0]) - 2.0) / 1.0).tolist()  → [-1.0, 1.0]
#   예) float(np.std([1.0, 3.0]))  → 1.0
# ★자세한 설명: oil.mean()·oil.std() 로 숫자 둘을 구하고, 칸마다 빼고 나눠 Z-score 배열 zoil 을 만들어. 결과의 평균은 0, 표준편차는 1 이 돼
#   찍힌 평균이 0.0000000000 근처인데 딱 0 이 아닐 수 있어. 소수 계산 오차 때문이라 정상이야
#   · std 의 분모는 n (ddof=0). pandas 의 std(ddof=1) 로 표준화하면 값이 아주 조금 달라
#   · 표준화는 모양(분포)을 바꾸지 않아. 한쪽으로 치우친 데이터는 표준화해도 치우쳐 있어
#   예) float(np.std(np.array([1.0, 3.0]), ddof=1))  → 1.4142135623730951
zoil = (oil - oil.mean()) / oil.std()
print("    oil 평균 %.4f / 표준편차 %.4f" % (oil.mean(), oil.std()))
print("    표준화 앞 5개    :", zoil[:5])
print("    표준화 뒤 4개    :", zoil[-4:])
print("    표준화한 것의 평균 / 표준편차: %.10f / %.10f" % (zoil.mean(), zoil.std()))

print()
print("[8-3] 네 센서를 전부 표준화해서 같이 놓으면")
# ★쉬운 설명: 진동은 빈칸이 있어서 nanmean, nanstd 로 표준화해야 해!
#   · 그냥 vib.mean() 을 쓰면 평균이 nan → 결과 50개가 전부 nan 이 돼
#   · 원래 빈칸인 자리는 표준화 뒤에도 nan 으로 남아~
#   예) np.isnan(np.array([1.0, 2.0]) - np.nan).tolist()  → [True, True]
# ★자세한 설명: nan 은 어떤 계산에 섞여도 결과를 nan 으로 만들어. 그래서 vib 는 nanmean·nanstd 로 기준을 구하고, eff·power 는 nan 이 없어 보통 mean·std 를 써
#   vib 의 nan 자리는 계산 뒤에도 nan 으로 남아서, 나중에 비교(> 3)하면 False 로 조용히 빠져
#   · 열마다 어떤 함수를 쓸지 헷갈리면 처음부터 전부 nan 함수로 써도 결과는 같아 (nan 이 없으면 동작이 똑같아)
#   · 표준화 결과들은 단위가 없어서 zoil·zvib·zeff 를 같은 기준(±2, ±3)으로 비교할 수 있어
#   예) float(np.nanmean(np.array([1.0, 3.0])))  → 2.0
zvib = (vib - np.nanmean(vib)) / np.nanstd(vib)
zeff = (eff - eff.mean()) / eff.std()
zpow = (power - power.mean()) / power.std()
print("    시점 47~50 의 표준화 값")
print("      oil :", zoil[-4:])
print("      vib :", zvib[-4:])
print("      eff :", zeff[-4:])
print("      pow :", zpow[-4:])
print("    7-1 에서 0 개였던 진동이 여기서는 3 을 넘습니다")


# ====================================
# Z-score로 이상 고르기 - 3시그마 규칙
# ====================================
# 8번에서 만든 표준화 값(Z-score)에 기준선 하나를 그으면 이상 탐지가 됩니다.
# Z-score = (값 - 평균) / 표준편차.
# "이 값이 평균에서 표준편차 몇 개만큼 떨어져 있나"를 나타내는 숫자입니다.
# z가 2면 "평균 표준편차 2개만큼 위" 라는 뜻.
#
# 시그마 = 표준편차를 가리키는 그리스 글자의 이름
# "3시그마" = "표준편차 3개만큼" 이라는 뜻이고, Z가 3이라는 말과 같습니다.
# 현장에서는 쓰리 시그마 라고 영어로 말하는 사람이 더 많습니다.
#

# 3시그마 규칙 =  "|Z| 가 3을 넘으면 이상으로 본다"는 널리 쓰는 관습입니다.
# 왜 3인가? = 값이 좌우 대칭인 산 모양으로 흩어져 있을 때 |Z| > 3 인 값은
# 전체의 0.3% 정도밖에 안나옵니다. 그래서 "천 개 중 셋 꼴로 드물다"를
# 기준으로 삼은 것.

# -중요- 3은 약속입니다. 자연법칙이 아니예요. 2로 하는 현장도 4로 하는 현장도 있습니다.
# "좌우 대칭인 산 모양"
print("=" * 60)
print("[9] Z-score 로 이상을 고르기")


zabs = np.abs(zoil)  # 절댓값. 위로 튄 것과 아래로 튄 것을 같이 보려고
print("    oil 의 |Z| 앞 5개:", zabs[:5])
# ★쉬운 설명: argmax = 제일 큰 값의 '자리 번호' 를 알려줘~
#   · cycle[zabs.argmax()] 는 그 자리의 시점(cycle 값)이야
#   · 자리 번호는 0부터라서 cycle 번호와 1 차이가 나. 그래서 cycle 에서 꺼내는 것!
#   예) int(np.array([3, 9, 5]).argmax())  → 1
#   예) int(np.array([3, 9, 5]).max())  → 9
# ★자세한 설명: argmax 는 가장 큰 값이 '처음' 나오는 위치 번호(정수)를 돌려줘. 같은 최댓값이 여러 개면 맨 앞 번호만 줘
#   cycle[번호] 로 그 위치의 시점 값을 꺼내고, zabs > 3 마스크로 3 시그마 밖 시점을 한꺼번에 골라
#   · nan 이 있으면 argmax 는 nan 의 위치를 돌려줘 (nan 을 최대로 봐). nan 을 무시하려면 np.nanargmax 를 써
#   · 2차원 배열에 axis 없이 argmax 를 쓰면 '펼친 1차원 기준' 번호가 나와. 행·열로 바꾸려면 np.unravel_index 를 써
#   예) int(np.array([1.0, np.nan, 3.0]).argmax())  → 1
#   예) int(np.nanargmax(np.array([1.0, np.nan, 3.0])))  → 2
print("    |Z| 가 가장 큰 값: %.4f / 그 시점 %d" % (zabs.max(), cycle[zabs.argmax()]))
print("    3 시그마 밖 개수 :", (zabs > 3).sum(), "/ 시점", cycle[zabs > 3].astype(int))
print("    2 시그마 밖 개수 :", (zabs > 2).sum(), "/ 시점", cycle[zabs > 2].astype(int))

# argmax = '가장 큰 값이 몇 번째에 있나'를 알려주는 함수!
# max는 값을 주고 argmax는 자리를 준다. 짝으로 외우기!
# argmin은 가장 작은 값의 자리!


print()
print("[9-1] 같은 일을 진동으로 (nan 이 섞인 열)")
zvabs = np.abs(zvib)
print(
    "    3 시그마 밖 개수 :", (zvabs > 3).sum(), "/ 시점", cycle[zvabs > 3].astype(int)
)
print(
    "    2 시그마 밖 개수 :", (zvabs > 2).sum(), "/ 시점", cycle[zvabs > 2].astype(int)
)
print("    nan 자리의 |Z|   :", zvabs[np.isnan(vib)][:3])
# 왜 nan  자리의 |Z|가 nan 인가 -z-score는 (값-평균) / 표준편차
# 값이 nan 이니 뺄셈도 나눗셈도 nan이 됩니다.
# 그리고 nan은 어떤 비교에도 False를 줍니다. 그래서 > 3 세변 조용히 빠짐 ㅋㅋ.


print("    nan 은 > 3 비교에서 False 가 되어 조용히 빠집니다")


# =========================================
# 10. 이상치가 자기를 숨기는 장면
# =========================================
# 9번은 운이 좋았습니다. 이번에는 다이캐스팅 사이클타임으로 같은 일을 해 봅니다.
# 숫자를 먼저 눈으로보고, 분석 전에 눈으로 보는 건 언제나 남는 장사입니다.

print("=" * 60)
print("[10] 이상치가 자기를 숨기는 장면")

print("    사이클타임 50개를 눈으로 보기")
print("      1~10 번 :", ct[:10])
print("      41~50번 :", ct[40:])
print("    눈으로 수상한 것: 시점 43 · 46 · 48 · 50")

print()
print("[10-1] 1차 - 50개 전부로 평균과 표준편차를 재서 3시그마")
mean0, sd0 = ct.mean(), ct.std()
z0 = np.abs(ct - mean0) / sd0
print("    평균 %.2f / 표준편차 %.2f" % (mean0, sd0))
# ★쉬운 설명: 중앙값 = 줄 세웠을 때 한가운데 값이야!
#   · 튀는 값이 있어도 거의 안 흔들려. 평균은 확 끌려가고~
#   · 평균과 중앙값이 많이 다르면 "튀는 값이 있나?" 하고 의심해 봐
#   · mean0, sd0 = A, B 처럼 쉼표로 쓰면 변수 두 개에 한 번에 담겨
#   예) float(np.median([1, 2, 100]))  → 2.0
# ★자세한 설명: np.median 은 값을 정렬해 가운데 값을 float 로 돌려줘. 튀는 값이 아무리 커도 '순서'만 보니까 거의 안 움직여
#   z0 > 3 은 bool 마스크라서 tick[z0 > 3] 로 그 위치의 사이클 번호를 골라 정수로 바꿔 찍어
#   · 이상값이 평균과 std 를 함께 끌어올려서 z 가 작아지는 현상을 '가림(masking) 효과'라고 해. 그래서 임계값을 낮춰도 개수가 안 변할 수 있어
#   · np.median 은 배열 메서드가 없어서 ct.median() 은 AttributeError
#   예) float(np.mean([1, 2, 100]))  → 34.333333333333336
print("    중앙값 %.2f  <- 평균과 이만큼 다릅니다" % np.median(ct))
print("    3시그마 밖:", (z0 > 3).sum(), "개 / 시점", tick[z0 > 3].astype(int))
print("    2시그마 밖:", (z0 > 2).sum(), "개 / 시점", tick[z0 > 2].astype(int))
print("    임계값을 2 로 낮춰도 개수가 그대로입니다")

print()
print("[10-2] 2차 - 1차에서 잡힌 것을 빼고 다시 재기")
# ★쉬운 설명: keep = "살려둘 값" 을 True 로 표시한 명단이야~
#   · ct[keep] 은 True 인 값만! 이걸로 평균과 표준편차를 다시 재
#   · 그런데 z1 은 ct 전체 50개에 대해 계산해. 뺐던 값도 다시 심사받는 거야
#   · True/False 배열을 '마스크' 라고 불러
#   예) int((np.array([0.5, 4.0, 1.0]) <= 3).sum())  → 2
# ★자세한 설명: keep 은 bool 배열이고, ct[keep] 은 True 인 값만 복사한 새 배열이야. mean1, sd1 = A, B 는 튜플 언패킹으로 두 값을 한 번에 담아
#   z1 은 ct '전체'에서 새 기준(mean1, sd1)을 빼고 나눠서, 빠졌던 값도 다시 판정받아
#   · keep.sum() 은 남은 개수야. 이게 0 이면 평균이 nan 이 되니 확인해 줘
#   · z0 에 nan 이 있으면 nan <= 3 은 False 라서 keep 에서 빠져
#   예) bool(np.nan <= 3)  → False
keep = z0 <= 3
mean1, sd1 = ct[keep].mean(), ct[keep].std()
z1 = np.abs(ct - mean1) / sd1
print("    남은 개수 %d / 평균 %.2f / 표준편차 %.2f" % (keep.sum(), mean1, sd1))
print("    3시그마 밖:", (z1 > 3).sum(), "개 / 시점", tick[z1 > 3].astype(int))

print()
print("[10-3] 멈출 때까지 반복")
# ★쉬운 설명: np.ones(..., dtype=bool) = 전부 True 인 배열 만들기!
#   · 처음엔 "모두 성한 값" 으로 시작하는 거야
#   · dtype=bool 을 빼면 1.0 이 들어간 소수 배열이 돼서 마스크로 못 써~
#   예) np.ones(3, dtype=bool).tolist()  → [True, True, True]
# ★자세한 설명: np.ones(개수, dtype=bool) 은 모든 칸이 True 인 bool 배열을 만들어. 처음엔 '전부 성한 값'으로 시작하는 마스크야
#   ct.size 를 써서 ct 와 길이가 같게 맞췄기 때문에 ct[mask] 에 바로 쓸 수 있어
#   · dtype 없이 만든 1.0 배열을 ct[...] 에 넣으면 bool 마스크가 아니라 '번호'로 해석하려다 IndexError 가 나
#   · np.full(ct.size, True) 도 같은 결과야
#   예) np.full(2, True).dtype.name  → 'bool'
mask = np.ones(ct.size, dtype=bool)


# ★쉬운 설명: 이상치 빼고 다시 재기를 결과가 안 바뀔 때까지 반복해~
#   · range(1, 6) 은 1, 2, 3, 4, 5 (끝 6은 빠져!)
#   · far 는 이번에 이상인 자리, ~far 는 성한 자리
#   · 새 명단(~far)이 지난 명단(mask)과 같으면 break 로 반복 탈출!
#   · mask = ~far 로 명단을 갱신하고 다음 차수로 가
#   예) list(range(1, 6))  → [1, 2, 3, 4, 5]
# ★자세한 설명: 바퀴마다 mask 가 True 인 값으로 평균·표준편차를 다시 구하고, 전체 ct 를 그 기준으로 판정해 far 를 만들어
#   np.abs(ct - m) / s > 3 은 나눗셈이 비교보다 먼저 계산돼서 괄호 없이도 의도대로 돼 (산술 연산이 비교보다 우선)
#   · range(1, 6) 이라 최대 5번만 돌아. 그 안에 안 멈추면 그냥 끝나니까, 수렴했는지 마지막 출력으로 확인해 줘
#   · 판정이 안 바뀌는지는 np.array_equal(mask, ~far) 로 보면 돼. mask == ~far 는 칸마다 배열이라 if 에 못 써
#   예) 1 + 2 * 3 > 6  → True
for turn in range(1, 6):
    m, s = ct[mask].mean(), ct[mask].std()
    far = np.abs(ct - m) / s > 3
    print(
        "    %d차: 성한 값 %2d개 / 평균 %8.2f / 표준편차 %8.2f -> 3시그마 밖 %d개 %s"
        % (turn, mask.sum(), m, s, far.sum(), tick[far].astype(int))
    )
    if np.array_equal(~far, mask):
        print("    %d차에서 결과가 안 바뀝니다. 여기서 멈춥니다." % turn)
        break
    mask = ~far


# ===========================================
# 11. 임계값을 바꿔 보기 사분위수라는 다른 자로 검산
# ===========================================
# 10번에서 "임계값을 2 로 낮춰도 그대로"를 봤습니다. 끝까지 내려 봅니다.

print("=" * 60)
print("[11] 임계값을 바꿔 보기 · 그리고 다른 자로 검산")

print("    1차 평균·표준편차로 임계값만 바꾸면")
for t in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(
        "      |Z| > %.1f  ->  %2d 개  %s"
        % (t, (z0 > t).sum(), tick[z0 > t].astype(int))
    )

print()
print("    마지막 차수 평균·표준편차로 같은 임계값을 쓰면")
mf, sf = ct[mask].mean(), ct[mask].std()
zf = np.abs(ct - mf) / sf
for t in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(
        "      |Z| > %.1f  ->  %2d 개  %s"
        % (t, (zf > t).sum(), tick[zf > t].astype(int))
    )


print()
print("[11-1] 사분위수로 한 번에 - 평균을 안 쓰는 자")
# ★쉬운 설명: percentile = 작은 순으로 줄 세워서 25%, 75% 위치의 값 찾기!
#   · q1 = 1사분위, q3 = 3사분위, IQR = q3 - q1 (가운데 절반의 폭)
#   · q1 - 1.5×IQR 아래, q3 + 1.5×IQR 위면 "바깥" 으로 봐
#   · 평균을 안 쓰니까 튀는 값에 잘 안 속아~
#   예) np.percentile([1, 2, 3, 4, 5], [25, 75]).tolist()  → [2.0, 4.0]
# ★자세한 설명: np.percentile(배열, [25, 75]) 는 정렬한 값 사이를 선형 보간해서 25%·75% 위치의 값 2개를 배열로 돌려주고, q1, q3 = ... 로 하나씩 받아
#   IQR 은 가운데 50% 의 폭이고, 1.5 × IQR 은 상자그림(boxplot)의 수염 길이와 같은 관례값이야
#   · 보간 방식은 method 인자로 바꿀 수 있어. pandas 의 quantile 기본값과 같은 'linear' 라서 둘이 결과가 같아
#   · nan 이 있으면 결과가 nan. np.nanpercentile 을 써
#   예) np.percentile([1, 2, 3, 4], 50).item()  → 2.5
q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr

print("    1사분위 %.2f / 3사분위 %.2f / IQR %.2f" % (q1, q3, iqr))
print("    바깥 경계: %.2f 아래 또는 %.2f 위" % (low, high))
# ★쉬운 설명: | 는 "또는" 이야. 너무 낮거나 너무 높으면 True!
#   · 배열 조건에는 or 대신 |, and 대신 & 를 써
#   · 조건마다 괄호 필수! 빼먹으면 에러 나. 단골 실수야~
#   예) ((np.array([1, 5, 9]) < 3) | (np.array([1, 5, 9]) > 7)).tolist()  → [True, False, True]
# ★자세한 설명: (ct < low) | (ct > high) 는 두 bool 배열을 칸마다 OR 해서, 한쪽이라도 True 면 True 인 새 배열을 만들어
#   tick[far_iqr] 로 그 시점들을 고르고, np.array_equal 로 10-3 의 반복 3시그마 결과와 같은 시점인지 한 번에 비교해
#   · | 는 비교 연산자보다 먼저 계산돼서 괄호가 없으면 low | ct 를 먼저 하려다 에러가 나거나 엉뚱한 값이 나와
#   · 비교 결과가 같아도 두 방법은 기준이 달라 (평균·표준편차 vs 사분위). 데이터가 바뀌면 다를 수 있어
#   예) (np.array([1, 9]) < 3) | (np.array([1, 9]) > 7)  → array([ True,  True])
far_iqr = (ct < low) | (ct > high)
print("    바깥 개수:", far_iqr.sum(), "개 / 시점", tick[far_iqr].astype(int))
print(
    "    10-3 의 마지막 차수와 같은 답인가:",
    np.array_equal(tick[far_iqr], tick[zf > 3]),
)
