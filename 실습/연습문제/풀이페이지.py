# 연습문제를 브라우저에서 푸는 페이지.  실행: python 풀이페이지.py   (자가 점검: python 풀이페이지.py --check)
# 입력한 코드는 이 PC의 파이썬으로 실행된다. 그래서 127.0.0.1 에서만, 이 페이지의 요청만 받는다.
import ast, builtins, itertools, json, os, pathlib, re, secrets, subprocess, sys, tempfile, textwrap, time, webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
PORT = 8765
TOKEN = secrets.token_hex(16)
MARK = "\x00OUT\x00"
IMG = "\x00IMG\x00"
RUNNER = f"""
import sys, io, base64, json, traceback
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def show(*a, **k):
    for n in plt.get_fignums():
        b = io.BytesIO(); plt.figure(n).savefig(b, format="png", bbox_inches="tight")
        print({IMG!r} + base64.b64encode(b.getvalue()).decode())
    plt.close("all")
plt.show = show
job = json.load(sys.stdin)
g = {{"__name__": "__main__", "__file__": job["file"]}}
for i, code in enumerate(job["codes"]):
    if i == len(job["codes"]) - 1:
        print({MARK!r})
    try:
        exec(compile(code, "앞 문제 코드" if 0 < i < len(job["codes"]) - 1 else "내 코드", "exec"), g)
    except BaseException:
        if i < len(job["codes"]) - 1:
            print({MARK!r}); print("[앞 문제 코드(또는 준비 코드)에서 에러]")
        print(traceback.format_exc(limit=-1)); break
    plt.close("all") if i < len(job["codes"]) - 1 else show()
"""


# 문제 파일에 원래 있는 뼈대 줄. 이것과 똑같지 않은 줄은 모두 사용자 코드로 보고 지키거나 옮긴다
SCAFFOLD = re.compile(r"""# TODO(: 여기에 코드를 작성하세요)?|# *[=─]{5,} *|print\("(\[문제 \d+\]|=+ ?(문제 \d+|실습\d+) ?=+)"\)""")


def user_code(body):
    return "\n".join(l for l in body.split("\n") if not SCAFFOLD.fullmatch(l.rstrip())).strip("\n")


def load(unit, folder=HERE):
    """NN_문제.py / NN_정답.py → 준비 코드와 문제 목록"""
    q = (folder / f"{unit}_문제.py").read_text(encoding="utf-8-sig")
    a = (HERE / f"{unit}_정답.py").read_text(encoding="utf-8-sig")
    head = r"^# (?:-+ |── )?문제 (\d+) *[\[(](초급|중급|고급)[\])].*\n"  # 단원마다 구분선 모양이 다르다
    parts = re.split(head, q, flags=re.M)
    ans = re.split(head, a, flags=re.M)
    label = r"^print\(.*(문제 \d+|실습\d+).*\)\n?"
    answers = {int(n): re.sub(label, "", c, flags=re.M).strip() for n, c in zip(ans[1::3], ans[3::3])}
    problems, links = [], csv_links(parts[0])
    for n, level, block in zip(parts[1::3], parts[2::3], parts[3::3]):
        meta = re.match(r"(?:#(?! TODO| =).*\n)*", block)[0]
        body = block[len(meta):]
        meta = re.sub(r"^# ?", "", meta, flags=re.M)
        m = re.search(r"^\[?예상 결과\]?(?: \(출력\))? *\n((?:(?![ \t]*\n|힌트:|예상 결과).*\n)*)", meta, flags=re.M)
        expected = textwrap.dedent(m[1]).strip("\n") if m else ""
        text = meta[: m.start()] + meta[m.end() :] if m else meta
        hint = "\n".join(re.findall(r"^힌트:.*", text, flags=re.M))
        text = re.sub(r"^힌트:.*\n?", "", text, flags=re.M)
        # 파일에 이미 풀어 둔 코드가 있으면 처음 화면에 보여 준다
        mine = user_code(body)
        problems.append({"n": int(n), "level": level, "text": text.strip(), "expected": expected,
                         "hint": hint, "mine": mine, "answer": answers.get(int(n), ""),
                         "csv": csv_previews(links, text, answers.get(int(n), ""))})
    for i, p in enumerate(problems):
        p["deps"] = carried(parts[0], problems, i)
    return re.sub(r"(^# =+\n)+\Z", "", parts[0], flags=re.M), problems


def names_of(code):
    """코드가 만들어 두는 이름들과, 먼저 만들지 않고 쓰는(=밖에서 가져오는) 이름들"""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set(), []
    made, free = set(), []

    class V(ast.NodeVisitor):
        def use(self, name):
            if name not in made and name not in free:
                free.append(name)
        def visit_Name(self, n):
            self.use(n.id) if isinstance(n.ctx, ast.Load) else made.add(n.id)
        def visit_Assign(self, n):  # 오른쪽을 먼저 계산한 뒤 이름이 생긴다
            self.visit(n.value)
            [self.visit(t) for t in n.targets]
        def visit_AugAssign(self, n):
            self.visit(n.value)
            self.use(n.target.id) if isinstance(n.target, ast.Name) else self.visit(n.target)
        def visit_For(self, n):
            self.visit(n.iter)
            self.visit(n.target)
            [self.visit(x) for x in n.body + n.orelse]
        def comp(self, n):
            for g in n.generators:
                self.visit(g.iter)
                self.visit(g.target)
                [self.visit(c) for c in g.ifs]
            [self.visit(x) for x in ([n.key, n.value] if isinstance(n, ast.DictComp) else [n.elt])]
        visit_ListComp = visit_SetComp = visit_GeneratorExp = visit_DictComp = comp
        def func(self, n):
            if hasattr(n, "name"):
                made.add(n.name)
            made.update(a.arg for a in n.args.posonlyargs + n.args.args + n.args.kwonlyargs + [n.args.vararg, n.args.kwarg] if a)
            self.generic_visit(n)
        visit_FunctionDef = visit_AsyncFunctionDef = visit_Lambda = func
        def visit_ClassDef(self, n):
            made.add(n.name)
            self.generic_visit(n)
        def visit_Import(self, n):
            made.update((a.asname or a.name).split(".")[0] for a in n.names)
        visit_ImportFrom = visit_Import
        def visit_ExceptHandler(self, n):
            n.name and made.add(n.name)
            self.generic_visit(n)

    V().visit(tree)
    return made, free


def carried(pre, problems, i):
    """i번째 문제 정답이 앞 문제에서 이어 쓰는 이름 → [{from: 문제 번호, names: [...], files: [...]}]"""
    ready = names_of(pre)[0] | set(dir(builtins))
    found = {}
    for name in names_of(problems[i]["answer"])[1]:
        if name in ready:
            continue
        src = next((q for q in reversed(problems[:i]) if name in names_of(q["answer"])[0]), None)
        if src:
            found.setdefault(src["n"], {"from": src["n"], "names": [], "files": [c["name"] for c in src["csv"]]})["names"].append(name)
    return sorted(found.values(), key=lambda d: d["from"])


def csv_links(pre):
    """준비 코드의 변수 → 그 값이 나온 CSV 파일 이름들"""
    return {v: {n} for v, n in re.findall(r"""^(\w+) *=.*\bdp\(["']([^"']+\.csv)["']\)""", pre, flags=re.M)}


def csv_previews(links, text, answer):
    """문제와 연관된 CSV 의 앞부분 (제목 줄 + 10줄). 정답에서 새로 만든 변수도 links 에 이어 둔다"""
    used = text + "\n" + answer
    names = set(re.findall(r"[\w가-힣]+\.csv", used))
    for var, files in links.items():
        if re.search(rf"(?<![A-Za-z0-9_.]){var}(?![A-Za-z0-9_])", used):
            names |= files
    for targets in re.findall(r"^[ \t]*([A-Za-z_]\w*(?: *, *[A-Za-z_]\w*)*) *=(?!=)", answer, flags=re.M):
        for var in re.findall(r"\w+", targets):
            links[var] = links.get(var, set()) | names
    out = []
    for name in sorted(names):
        path = next((d / "data" / name for d in (HERE, HERE.parent, HERE.parent.parent) if (d / "data" / name).is_file()), None)
        if path:
            with path.open(encoding="utf-8-sig", errors="replace") as fp:
                lines = [l.rstrip("\n") for l in itertools.islice(fp, 12)]
            out.append({"name": name, "head": "\n".join(lines[:11] + ["..."] * (len(lines) > 11))})
    return out


def library():
    """코드 라이브러리 사전 (코드라이브러리.json)"""
    return json.loads((HERE / "코드라이브러리.json").read_text(encoding="utf-8"))


def exam():
    """단원 이해도 평가 문제. 실습/이해도점검.html 의 UNITS·MORE 를 그대로 읽는다 (단원 번호 → 문제 목록)"""
    html = (HERE.parent / "이해도점검.html").read_text(encoding="utf-8")
    def literal(name):
        body = re.search(rf"^const {name} = (\[.*?^\]);", html, flags=re.M | re.S)[1]
        return json.loads(re.sub(r",(\s*[\]}])", r"\1", re.sub(r"^\s*//.*$", "", body, flags=re.M)))
    return {unit[0][:2]: unit[1] + more for unit, more in zip(literal("UNITS"), literal("MORE"))}  # 이름 앞 두 자리가 단원 번호 (11 은 없음)


NCS_DIR = pathlib.Path(os.environ.get("NCS_DIR") or r"C:\Users\User\Desktop\춘식이의 놀이터\output\NCS")  # 문제 파일은 저장소가 아니라 놀이터에 둔다


def ncs_files():
    """NCS 문제 풀기 영역 파일 (01_의사소통_날짜.json 처럼 번호로 시작). 놀이터 폴더가 없으면 저장소 옆 NCS 폴더를 본다"""
    return sorted((NCS_DIR if NCS_DIR.is_dir() else HERE / "NCS").glob("[0-9][0-9]_*.json"))


def ncs_load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ncs_problems(d):
    """NCS 영역 파일 형식 점검: 문제마다 보기 4개(서로 다름·번호표 없음)·정답 번호 0~3·해설"""
    qs = d["questions"]
    assert d.get("title") and len(qs) >= 5, "제목이나 문제 수가 모자라"
    for i, q in enumerate(qs, 1):
        c = q["choices"]
        assert q["level"] in ("초급", "중급", "고급") and q["type"] and q["q"].strip() and q["why"].strip(), (i, "빈 항목")
        assert len(c) == 5 and len(set(c)) == 5 and all(x.strip() for x in c), (i, "보기가 5개가 아니거나 겹쳐")
        assert not any(re.match(r"\s*([①-⑤]|\(?[1-5A-E][).]\s)", x) for x in c), (i, "보기에 번호표가 붙어 있어")
        assert isinstance(q["answer"], int) and 0 <= q["answer"] < 5, (i, "정답 번호 범위")
    levels = Counter(q["level"] for q in qs)
    assert len(qs) == 10 and max(levels.values()) - min(levels[l] for l in ("초급", "중급", "고급")) <= 1, f"한 영역은 10문제, 난이도 비율은 비슷하게(3·4·3): {dict(levels)}"
    top = Counter(q["answer"] for q in qs).most_common(1)[0][1]
    assert top <= len(qs) * 0.3, "정답 번호가 한쪽에 몰려 있어"
    return len(qs)


def study_files():
    """학습 화면에 보여 줄 01~10 단원 파일 (저장소 맨 위 폴더)"""
    return {p.name[:2]: p for p in sorted(HERE.parents[1].glob("[0-9][0-9]_*.py")) if p.name[:2] != "11"}  # 11(종합실습)은 문제 풀기에만. 12단원부터는 자동으로 들어온다


# 단원 파일 맨 위의 dp() 소개는 단원 내용과 상관없어서 학습 화면에서는 숨긴다. 따라치기 칸에는 같은 dp 를 미리 깔아 둔다
DP_PRELUDE = """
import os
def dp(name):
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join("data", name), os.path.join(here, "data", name), os.path.join(here, "..", "data", name)):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)
"""


def split_dp(code):
    """코드에서 def dp(...) 함수 한 덩어리를 빼고 (나머지, 뺀 줄들) 로 돌려준다"""
    lines = code.split("\n")
    start = next((i for i, l in enumerate(lines) if l.startswith("def dp(")), None)
    if start is None:
        return code, []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].strip() and not lines[i][0].isspace()), len(lines))
    return "\n".join(lines[:start] + lines[end:]).strip("\n"), lines[start:end]


def plain_paths(text):
    """학습 화면용: `LOT = dp("a.csv")` → `LOT = "data/a.csv"` (dp 를 모르고도 읽히게)"""
    return re.sub(r'^(\w+ *= *)dp\(("[^"]+")\)', lambda m: f'{m[1]}"data/{m[2][1:]}', text, flags=re.M)


def study(unit):
    """단원 파일 → 구분선(# ====) 제목별 섹션, 각 섹션은 설명(note)과 코드(code) 덩어리"""
    path = study_files()[unit]
    text = path.read_text(encoding="utf-8-sig")
    bar = r"# *[=─]{5,} *\n"
    parts = re.split(rf"^{bar}((?:(?!{bar})#.*\n){{1,6}}?){bar}", text, flags=re.M)
    sections = []
    for head, body in zip([""] + parts[1::2], parts[0::2]):
        lines = [l for l in (re.sub(r"^# ?", "", x).strip() for x in head.split("\n")) if l]
        blocks = []
        for line in body.split("\n"):
            if re.fullmatch(r"# *[=─]{5,} *", line):
                continue
            kind = "note" if line.startswith("#") else "code" if line.strip() else None
            line = re.sub(r"^# ?", "", line) if kind == "note" else line
            if kind is None:  # 빈 줄은 앞 덩어리에 붙인다
                if blocks:
                    blocks[-1][1].append("")
            elif blocks and blocks[-1][0] == kind:
                blocks[-1][1].append(line)
            else:
                blocks.append((kind, [line]))
        blocks = [{"kind": k, "text": "\n".join(v).strip("\n")} for k, v in blocks]
        for i, b in enumerate(blocks):
            if b["kind"] == "code" and "def dp(" in b["text"]:
                b["text"] = split_dp(b["text"])[0]
                if i and blocks[i - 1]["kind"] == "note" and re.search(r"\bdp\b", blocks[i - 1]["text"]):
                    blocks[i - 1]["text"] = ""  # dp 를 풀어 쓴 설명
            elif b["kind"] == "note":  # 한 줄 곁다리: "dp() 가 ... 같은 방식입니다"
                b["text"] = "\n".join(l for l in b["text"].split("\n") if "dp() 가 data 폴더" not in l)
                b["text"] = b["text"].replace("dp 함수를 불러서 ", "").replace("dp() 로 ", "")
            if b["kind"] == "code":
                b["text"] = plain_paths(b["text"])
        blocks = [b for b in blocks if b["text"]]
        if lines or blocks:
            sections.append({"title": " ".join(lines) or "시작하기 (준비 코드)", "blocks": blocks})
    notes = HERE / "학습정리" / f"{unit}.json"  # 묶음 목차와 형광펜 (없으면 원래 섹션 그대로)
    extra = json.loads(notes.read_text(encoding="utf-8")) if notes.exists() else {}
    if extra.get("groups"):
        starts = [g["start"] for g in extra["groups"]] + [len(sections)]
        sections = [{"title": g["title"], "blocks": [b for x in sections[a:z] for b in [{"kind": "head", "text": x["title"]}, *x["blocks"]]]}
                    for g, a, z in zip(extra["groups"], starts, starts[1:])]
    return {"title": extra.get("title") or path.stem[3:].replace("_", " ").strip(),"sections": sections, "highlights": extra.get("highlights", [])}


def save(unit, n, code, folder=HERE):
    """정답 코드를 NN_문제.py 의 실습 N 표시 아래에 넣는다. 원래 파일은 .백업 에 남긴다"""
    path = folder / f"{unit}_문제.py"
    raw = path.read_bytes()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    heads = list(re.finditer(r"^# (?:-+ |── )?문제 (\d+) *[\[(](?:초급|중급|고급)", text, flags=re.M))
    i = next(i for i, h in enumerate(heads) if int(h[1]) == n)
    start, end = heads[i].start(), heads[i + 1].start() if i + 1 < len(heads) else len(text)
    block = text[start:end]
    body_at = re.match(r".*\n(?:#(?! TODO| =).*\n)*", block).end()  # 제목과 설명 주석 뒤부터
    tail = re.search(r"(?:^# *[=─]{5,} *\n)*\Z", block[body_at:], flags=re.M)[0]  # 다음 문제의 구분선은 남긴다
    body = block[body_at : len(block) - len(tail)]
    scaffold = [l for l in body.split("\n") if SCAFFOLD.fullmatch(l.rstrip())]
    if not any("=" in l and l.startswith("print(") for l in scaffold):
        return False
    new = text[: start + body_at] + "\n".join(scaffold) + "\n" + user_code(code) + "\n\n\n" + tail + text[end:]
    if b"\r\n" in raw:
        new = new.replace("\n", "\r\n")
    if new.encode("utf-8") != raw:
        backup = folder / ".백업"
        backup.mkdir(exist_ok=True)
        (backup / ".gitignore").write_text("*\n")
        (backup / f"{unit}_{time.strftime('%Y%m%d_%H%M%S')}.py").write_bytes(raw)
        path.write_bytes(new.encode("utf-8"))
    return True


def run(unit, codes):
    """준비 코드 + 1..N번 코드를 이어 실행하고 N번의 출력만 돌려준다"""
    return execute({"file": str(HERE / f"{unit}_문제.py"), "codes": [load(unit)[0], *codes]}, HERE)


def execute(job, cwd):
    try:
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", RUNNER], input=json.dumps(job), cwd=cwd,
                           capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    except subprocess.TimeoutExpired:
        return {"out": "30초를 넘겨서 멈췄어 (무한 루프인지 확인)", "images": []}
    out = p.stdout.rpartition(MARK + "\n")[2] if MARK in p.stdout else p.stdout + p.stderr
    lines = out.split("\n")
    return {"out": "\n".join(l for l in lines if not l.startswith(IMG)).rstrip(),
            "images": [l[len(IMG):] for l in lines if l.startswith(IMG)]}


def run_study(unit, code):
    """단원 학습의 따라치기 칸: 채점 없이, 그 단원 파일을 직접 실행하는 것처럼 돌린다"""
    path = study_files()[unit]
    return execute({"file": str(path), "codes": [DP_PRELUDE, code]}, path.parent)


def correct(out, expected):
    """예상 결과의 항목이 모두 출력되면 정답 (띄어쓰기·순서·괄호·쉼표, 소수 끝의 0, 덤으로 찍은 것은 안 본다)"""
    # 글자·영문·숫자 경계에서 잘라서 "로트A평균"처럼 붙여 써도 같게 본다
    def items(t):
        found = re.findall(r"""-?\d+(?:\.\d+)?|[가-힣]+|[A-Za-z_]+|[^\s\[\](){},:'"/\dA-Za-z_가-힣]+""", t)
        return Counter(x.rstrip("0").rstrip(".") if re.fullmatch(r"-?\d+\.\d+", x) else x for x in found)
    want = items(expected)
    return bool(want) and not want - items(out) and "Traceback" not in out


PAGE = (HERE / "풀이페이지.html").read_text(encoding="utf-8")


def units():
    return sorted(p.name[:2] for p in HERE.glob("??_문제.py"))


class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", code=200):
        raw = (body if isinstance(body, str) else json.dumps(body)).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self, need_token=True):
        ok = self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
        return ok and (not need_token or self.headers.get("X-Token") == TOKEN)

    def do_GET(self):
        if self.path == "/" and self.allowed(False):
            return self.send(PAGE.replace("__TOKEN__", TOKEN), "text/html")
        if not self.allowed():
            return self.send({}, code=403)
        if self.path == "/units":
            return self.send(units())
        if self.path == "/library":
            return self.send(library())
        if self.path == "/studies":
            return self.send({u: study(u)["title"] for u in study_files()})
        if self.path.startswith("/study?u="):
            u = self.path.removeprefix("/study?u=")
            return self.send({**study(u), "exam": exam().get(u, [])}) if u in study_files() else self.send({}, code=404)
        if self.path == "/ncs":
            return self.send([{"id": p.name[:2], "title": ncs_load(p)["title"]} for p in ncs_files()])
        if self.path.startswith("/ncs?u="):
            f = next((p for p in ncs_files() if p.name[:2] == self.path.removeprefix("/ncs?u=")), None)
            return self.send(ncs_load(f)) if f else self.send({}, code=404)
        u = self.path.removeprefix("/unit?u=")
        if u not in units():
            return self.send({}, code=404)
        pre, problems = load(u)
        self.send({"preamble": pre.strip(), "problems": problems})

    def do_POST(self):
        if not self.allowed() or self.path not in ("/run", "/try"):
            return self.send({}, code=403)
        job = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/try":
            return self.send(run_study(job["unit"], job["code"])) if job["unit"] in study_files() else self.send({}, code=404)
        if job["unit"] not in units():
            return self.send({}, code=404)
        result = run(job["unit"], job["codes"])
        expected = load(job["unit"])[1][job["n"]]["expected"]
        graph = result["images"] or "plt." in load(job["unit"])[1][job["n"]]["answer"]
        result["correct"] = correct(result["out"], expected) if expected and not graph else None
        if result["correct"]:
            now = load(job["unit"])[1][job["n"]]
            # 페이지를 연 뒤에 파일을 VS Code 등에서 고쳤으면 덮어쓰지 않는다
            result["changed"] = now["mine"] != job.get("base")
            result["saved"] = not result["changed"] and save(job["unit"], now["n"], job["codes"][-1])
            result["mine"] = load(job["unit"])[1][job["n"]]["mine"]
        self.send(result)

    def log_message(self, *a):
        pass


def check():
    """모든 단원의 정답 코드를 돌려 예상 결과와 맞는지 본다"""
    assert correct("2 1", "1 2") and correct("44 5", "44") and not correct("44", "행 수: 44") and not correct("1", "1 1") and not correct("", "44")
    assert run_study("01", "print(1 + 1)")["out"] == "2", "따라치기 실행 오류"
    assert run_study("01", 'print(dp("17_열처리.csv").endswith("17_열처리.csv"))')["out"] == "True", "따라치기 dp 준비 오류"
    assert not any(re.search(r"\bdp\b", b["text"]) for u in study_files() for x in study(u)["sections"] for b in x["blocks"]), "dp 소개가 학습 화면에 남아 있어"
    bad = 0
    q = exam()
    assert len(q) >= 10 and all(len(x) == 6 and all(len(i) == 2 or (len(set(i[1])) == 4 and 0 <= i[2] < 4) for i in x) for x in q.values()), "이해도 평가 문제 형식 오류"
    print("이해도 평가", len(q), "단원 OK")
    assert ncs_files(), "NCS 문제 파일이 없어"
    for f in ncs_files():
        print("NCS", f.name, ncs_problems(ncs_load(f)), "문제 OK")
    for e in library():  # 라이브러리 예제가 실행되고 적어 둔 결과와 같은지
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", e["example"]], capture_output=True, encoding="utf-8",
                           errors="replace", timeout=60, env={**os.environ, "MPLBACKEND": "Agg"})
        if p.returncode or p.stdout.rstrip() != e["output"].rstrip():
            bad += 1
            print("라이브러리 FAIL", e["name"], (p.stderr or p.stdout)[-200:])
    print("라이브러리", len(library()), "항목 OK")
    assert set(study_files()) >= {f"{i:02}" for i in range(1, 11)}, "학습 단원 파일 01~10 중 빠진 게 있어"
    for u, path in study_files().items():  # 단원 파일의 코드 줄이 학습 화면에서 빠지지 않았는지
        shown = "\n".join(b["text"] for x in study(u)["sections"] for b in x["blocks"] if b["kind"] == "code")
        source = path.read_text(encoding="utf-8-sig")
        hidden = split_dp(source)[1]  # 일부러 숨기는 def dp 줄들
        missing = Counter(l for l in plain_paths(source).split("\n") if l.strip() and not l.startswith("#")) - Counter(shown.split("\n")) - Counter(hidden)
        assert not missing, (u, list(missing)[:3])
        d = study(u)
        notes = "\n".join(b["text"] for x in d["sections"] for b in x["blocks"] if b["kind"] == "note")
        lost = [h for h in d["highlights"] if h not in notes]
        print("학습", u, len(d["sections"]), "묶음, 형광펜", len(d["highlights"]), f"(원문에서 못 찾음 {len(lost)}: {lost[:3]})" if lost else "")
    for u in units():
        problems = load(u)[1]
        assert len(problems) == 5 and all(p["answer"] for p in problems), f"{u}: 문제/정답 파싱 실패"
        for i, p in enumerate(problems):
            r = run(u, [x["answer"] for x in problems[: i + 1]])
            graph = r["images"] or "plt." in p["answer"]
            ok = "Traceback" not in r["out"] and (graph or not p["expected"] or correct(r["out"], p["expected"]))
            bad += not ok
            kind = "그래프" if graph else "자동채점" if p["expected"] else "예상결과 없음"
            print(u, p["n"], kind, "OK" if ok else "FAIL\n" + r["out"])
    with tempfile.TemporaryDirectory() as d:  # 저장 점검: 사본에 넣어도 문제는 그대로, 코드만 바뀐다
        for u in units():
            copy = pathlib.Path(d) / f"{u}_문제.py"
            copy.write_bytes((HERE / copy.name).read_bytes())
            for p in load(u)[1]:
                assert save(u, p["n"], f"x = {p['n']}", copy.parent), (u, p["n"], "저장 자리 없음")
            after = load(u, copy.parent)[1]
            assert [{**p, "mine": f"x = {p['n']}"} for p in load(u)[1]] == after, (u, "저장 후 문제가 달라짐")
    with tempfile.TemporaryDirectory() as d:  # 표시 위아래에 쓴 코드와 내 print·주석이 사라지거나 늘지 않는지
        copy = pathlib.Path(d) / "04_문제.py"
        copy.write_bytes((HERE / copy.name).read_bytes())
        mine = '# = 메모\nprint("문제 1 답:", 1)'
        for _ in range(3):
            assert save("04", 1, 'print("====================실습1====================")\n' + mine, copy.parent)
        assert load("04", copy.parent)[1][0]["mine"] == mine, load("04", copy.parent)[1][0]["mine"]
    print("저장 점검 통과" if not bad else "")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    url = f"http://127.0.0.1:{PORT}/"
    ThreadingHTTPServer.allow_reuse_address = False  # 두 번 켜면 조용히 겹치지 않고 에러가 나게
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:  # 이미 켜져 있으면 브라우저만 연다
        webbrowser.open(url)
        sys.exit()
    print("풀이 페이지:", url, "(끄려면 Ctrl+C)")
    webbrowser.open(url)
    server.serve_forever()
