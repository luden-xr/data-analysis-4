# 연습문제를 브라우저에서 푸는 페이지.  실행: python 풀이페이지.py   (자가 점검: python 풀이페이지.py --check)
# 입력한 코드는 이 PC의 파이썬으로 실행된다. 그래서 127.0.0.1 에서만, 이 페이지의 요청만 받는다.
import json, pathlib, re, secrets, subprocess, sys, tempfile, textwrap, time, webbrowser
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


def load(unit, folder=HERE):
    """NN_문제.py / NN_정답.py → 준비 코드와 문제 목록"""
    q = (folder / f"{unit}_문제.py").read_text(encoding="utf-8-sig")
    a = (HERE / f"{unit}_정답.py").read_text(encoding="utf-8-sig")
    head = r"^# (?:-+ |── )?문제 (\d+) *[\[(](초급|중급|고급)[\])].*\n"  # 단원마다 구분선 모양이 다르다
    parts = re.split(head, q, flags=re.M)
    ans = re.split(head, a, flags=re.M)
    label = r"^print\(.*(문제 \d+|실습\d+).*\)\n?"
    answers = {int(n): re.sub(label, "", c, flags=re.M).strip() for n, c in zip(ans[1::3], ans[3::3])}
    problems = []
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
        mine = re.sub(label + r"|^# (TODO|=).*\n?", "", body, flags=re.M).strip()
        problems.append({"n": int(n), "level": level, "text": text.strip(), "expected": expected,
                         "hint": hint, "mine": mine, "answer": answers.get(int(n), "")})
    return re.sub(r"(^# =+\n)+\Z", "", parts[0], flags=re.M), problems


def save(unit, n, code, folder=HERE):
    """정답 코드를 NN_문제.py 의 실습 N 표시 아래에 넣는다. 원래 파일은 .백업 에 남긴다"""
    path = folder / f"{unit}_문제.py"
    raw = path.read_bytes()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    heads = list(re.finditer(r"^# (?:-+ |── )?문제 (\d+) *[\[(](?:초급|중급|고급)", text, flags=re.M))
    i = next(i for i, h in enumerate(heads) if int(h[1]) == n)
    start, end = heads[i].start(), heads[i + 1].start() if i + 1 < len(heads) else len(text)
    marks = list(re.finditer(rf"^print\(.*=.*(?:문제 {n}|실습{n})(?!\d).*\)\n", text[start:end], flags=re.M))
    if not marks:
        return False
    cut = start + marks[-1].end()
    tail = re.search(r"(?:^# [=─]+\n)*\Z", text[cut:end], flags=re.M)[0]  # 다음 문제의 구분선은 남긴다
    new = text[:cut] + code.strip("\n") + "\n\n\n" + tail + text[end:]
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
    job = {"file": str(HERE / f"{unit}_문제.py"), "codes": [load(unit)[0], *codes]}
    try:
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", RUNNER], input=json.dumps(job), cwd=HERE,
                           capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    except subprocess.TimeoutExpired:
        return {"out": "30초를 넘겨서 멈췄어 (무한 루프인지 확인)", "images": []}
    out = p.stdout.rpartition(MARK + "\n")[2] if MARK in p.stdout else p.stdout + p.stderr
    lines = out.split("\n")
    return {"out": "\n".join(l for l in lines if not l.startswith(IMG)).rstrip(),
            "images": [l[len(IMG):] for l in lines if l.startswith(IMG)]}


def correct(out, expected):
    """예상 결과의 항목을 빠짐없이, 그 밖의 것 없이 출력하면 정답 (순서·줄바꿈·괄호·쉼표는 안 본다)"""
    items = lambda t: Counter(re.findall(r"""[^\s\[\](){},:'"/]+""", t))
    got = items(out)
    return bool(got) and got == items(expected) and "Traceback" not in out


PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>연습문제 풀이</title><style>
*{box-sizing:border-box}body{margin:0;height:100vh;display:flex;flex-direction:column;background:#1e252d;color:#dde4ea;font:15px/1.6 'Malgun Gothic',sans-serif}
header{padding:8px 16px;display:flex;gap:8px;flex-wrap:wrap;border-bottom:1px solid #3a4550}
main{flex:1;display:grid;grid-template-columns:2fr 3fr;min-height:0}section{overflow:auto;padding:16px;display:flex;flex-direction:column;gap:10px}
section+section{border-left:1px solid #3a4550}pre,textarea{font:14px/1.5 Consolas,'Malgun Gothic',monospace;background:#151b21;color:inherit;padding:10px;border-radius:6px;margin:0;white-space:pre-wrap}
textarea{border:1px solid #3a4550;min-height:45vh;white-space:pre;tab-size:4;resize:vertical}
select,button{font:inherit;padding:4px 14px;border-radius:6px;border:1px solid #4a5866;background:#2b353f;color:inherit;cursor:pointer}
button.go{background:#2563eb;border-color:#2563eb;color:#fff}button.on{border-color:#7fb0ff}.task{border:2px solid #7fb0ff;border-radius:8px;padding:10px 14px;font-size:17px}.task ol{margin:6px 0 0;padding-left:22px}
img{max-width:100%;background:#fff}
#party{position:fixed;inset:0;display:none;place-items:center;background:#000a;z-index:9;cursor:pointer;overflow:hidden}#party.on{display:grid}
#party strong{font-size:clamp(24px,min(6vw,8vh),80px);background:linear-gradient(90deg,#ff5e7e,#ffd23f,#3ee6a0,#4cc9ff,#c77dff,#ff5e7e);background-size:200%;-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 0 24px #fff8);animation:pop .7s cubic-bezier(.2,1.8,.4,1),shine 1s linear infinite}
#party i{z-index:1;position:absolute;left:50%;top:50%;width:10px;height:16px;animation:fly 1.8s cubic-bezier(.1,.7,.3,1) forwards}
#party .zoo{position:absolute;inset:0}
#party .zoo canvas{position:absolute;margin:-24px;width:48px;height:48px;image-rendering:pixelated;animation:dance .5s steps(2,jump-none) infinite alternate}
#party strong{position:relative;z-index:1;padding:0 20px}
@keyframes dance{from{transform:translateY(4px) rotate(-12deg)}to{transform:translateY(-12px) rotate(12deg)}}
@keyframes pop{from{transform:scale(0) rotate(-20deg)}}@keyframes shine{to{background-position:200%}}
@keyframes fly{to{transform:translate(var(--x),var(--y)) rotate(900deg);opacity:0}}
@media(prefers-reduced-motion:reduce){#party strong,#party .zoo canvas{animation:none}#party i{display:none}}
@media(max-width:800px){body{height:auto}main{display:block}}</style>
<div id="party" aria-hidden="true"></div>
<header><label>단원 <select id="unit"></select></label><span id="tabs"></span></header>
<main><section><h2 id="title"></h2><div class="task"><b>🎯 해야 할 일</b><ol id="todo"></ol></div><b>🖨️ 이렇게 출력하면 돼</b><pre id="expected"></pre>
<details><summary>사용할 코드</summary><pre id="codehint"></pre></details><details><summary>힌트</summary><pre id="hint"></pre></details><details id="ad"><summary>정답 보기</summary><pre id="answer"></pre></details></section>
<section><textarea id="code" spellcheck="false" aria-label="코드 입력"></textarea>
<div><button class="go" id="go">실행 (Ctrl+Enter)</button> <b id="result" role="status"></b></div>
<pre id="out"></pre><div id="imgs"></div>
<details><summary>준비 코드 (자동으로 먼저 실행돼)</summary><pre id="pre"></pre></details>
<small>앞 문제에서 쓴 코드는 자동으로 이어서 실행돼. Esc 를 누른 뒤 Tab 을 누르면 입력칸을 벗어나.</small></section></main>
<script>
const $=id=>document.getElementById(id), TOKEN="__TOKEN__";
let unit, data, cur=0, esc=false;
const key=n=>`ex:${unit}:${n}`, codeOf=p=>localStorage.getItem(key(p.n)) ?? p.mine;
async function api(url,body){const r=await fetch(url,{method:body?"POST":"GET",headers:{"X-Token":TOKEN},body:body&&JSON.stringify(body)});
 if(!r.ok) throw new Error("서버 응답 "+r.status+" (페이지를 새로고침해 줘)"); return r.json()}
function show(i){cur=i;const p=data.problems[i];
 $("title").textContent=`문제 ${p.n} (${p.level})`;for(const k of ["expected","hint","answer"])$(k).textContent=p[k];
 const lines=p.text.split("\\n"), isCode=l=>l.startsWith("코드 힌트:");
 $("codehint").textContent=lines.filter(isCode).join("\\n").replaceAll("코드 힌트: ","");
 // 파일에서 줄바꿈된 설명을 다시 이어 붙인 뒤 문장 단위 목록으로
 $("todo").replaceChildren(...lines.filter(l=>!isCode(l)).map(l=>l.trim()).join(" ").split(/(?<=[.?!])\\s+/).filter(Boolean).map(t=>{const li=document.createElement("li");li.textContent=t;return li}));
 $("code").value=codeOf(p);$("ad").open=false;$("out").textContent="";$("result").textContent="";$("imgs").replaceChildren();
 [...$("tabs").children].forEach((b,j)=>b.className=j==i?"on":"")}
async function pick(u){unit=u;data=await api("/unit?u="+u);$("pre").textContent=data.preamble;
 $("tabs").replaceChildren(...data.problems.map((p,i)=>{const b=document.createElement("button");b.textContent=p.n;b.onclick=()=>show(i);return b}));show(0)}
let timer;
function party(){const box=$("party"),msg=document.createElement("strong");msg.textContent="🎉 정답입니다! 🎉";
 const bits=Array.from({length:220},(_,i)=>{const c=document.createElement("i"),a=Math.random()*6.283,d=15+Math.random()*60;
  c.style.cssText=`background:hsl(${Math.random()*360} 95% 62%);animation-delay:${i%3*.35}s;--x:${Math.cos(a)*d}vw;--y:${Math.sin(a)*d+15}vh`;return c});
 // 이모지를 16x16 캔버스에 그린 뒤 크게 늘려 픽셀 동물로 만든다
 const zoo=document.createElement("div"),animals=[..."🐶🐱🐰🦊🐻🐼🐯🐸🐵🐧🐷🐥"].sort(()=>Math.random()-.5);zoo.className="zoo";
 zoo.append(...animals.map((e,i)=>{const c=document.createElement("canvas"),x=c.getContext("2d");c.width=c.height=16;
  x.font="13px 'Segoe UI Emoji'";x.textAlign="center";x.textBaseline="middle";x.fillText(e,8,9);
  const a=i/animals.length*6.283;c.style.left=`calc(50% + ${Math.cos(a)}*min(44vw,42vh))`;c.style.top=`calc(50% + ${Math.sin(a)}*min(44vw,42vh))`;c.style.animationDelay=-(i%2)*.5+"s";return c}));
 box.replaceChildren(zoo,...bits,msg);box.classList.add("on");clearTimeout(timer);timer=setTimeout(()=>box.classList.remove("on"),5000);box.onclick=()=>box.classList.remove("on")}
async function go(){if($("go").disabled)return;$("go").disabled=true;$("result").textContent="실행 중...";
 try{const at=`${unit}/${cur}`,r=await api("/run",{unit,n:cur,codes:data.problems.slice(0,cur+1).map(codeOf)});
  if(at!=`${unit}/${cur}`)return;
  $("out").textContent=r.out;$("result").textContent=r.correct===null?"그래프 문제는 눈으로 확인해 줘":r.correct?(r.saved?"✅ 정답! 문제 파일에도 저장했어":"✅ 정답! (파일 저장 자리를 못 찾았어)"):"❌ 빠진 항목이 있거나 예상 결과에 없는 게 출력됐어";
  if(r.correct)party();
  $("imgs").replaceChildren(...r.images.map(s=>{const m=new Image();m.src="data:image/png;base64,"+s;m.alt="실행 결과 그래프";return m}))}
 catch(e){$("result").textContent=e.message}finally{$("go").disabled=false}}
$("go").onclick=go;
$("code").oninput=e=>localStorage.setItem(key(data.problems[cur].n),e.target.value);
$("code").onkeydown=e=>{const t=e.target;
 if(e.ctrlKey&&e.key=="Enter"){e.preventDefault();go()}
 else if(e.key=="Tab"&&!esc&&!e.shiftKey){e.preventDefault();document.execCommand("insertText",false,"    ")}
 else if(e.key=="Enter"){e.preventDefault();const line=t.value.slice(0,t.selectionStart).split("\\n").pop();
  document.execCommand("insertText",false,"\\n"+line.match(/^ */)[0]+(line.trimEnd().endsWith(":")?"    ":""))}
 esc=e.key=="Escape"};
$("unit").onchange=e=>pick(e.target.value);
api("/units").then(us=>{$("unit").append(...us.map(u=>new Option(u,u)));pick(us[0])});
</script>"""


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
        u = self.path.removeprefix("/unit?u=")
        if u not in units():
            return self.send({}, code=404)
        pre, problems = load(u)
        self.send({"preamble": pre.strip(), "problems": problems})

    def do_POST(self):
        if not self.allowed() or self.path != "/run":
            return self.send({}, code=403)
        job = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if job["unit"] not in units():
            return self.send({}, code=404)
        result = run(job["unit"], job["codes"])
        expected = load(job["unit"])[1][job["n"]]["expected"]
        graph = result["images"] or "plt." in load(job["unit"])[1][job["n"]]["answer"]
        result["correct"] = correct(result["out"], expected) if expected and not graph else None
        if result["correct"]:
            n = load(job["unit"])[1][job["n"]]["n"]
            result["saved"] = save(job["unit"], n, job["codes"][-1])
        self.send(result)

    def log_message(self, *a):
        pass


def check():
    """모든 단원의 정답 코드를 돌려 예상 결과와 맞는지 본다"""
    assert correct("44 행 수:", "행 수: 44") and not correct("44", "행 수: 44") and not correct("44 5", "44") and not correct("", "44")
    bad = 0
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
