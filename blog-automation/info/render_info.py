#!/usr/bin/env python3
"""서비스 효과 요약 이미지(본문용 세로 1장)를 만든다.  사용법: render_info.py 설정.json 사진폴더 출력.jpg
휴대폰에서 폭 390px로 줄어도 읽히도록 글자는 34px 이상만 쓴다."""
import base64, io, json, pathlib, sys, subprocess, tempfile, urllib.request
from PIL import Image, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
cfg, src, out = json.load(open(sys.argv[1], encoding="utf8")), pathlib.Path(sys.argv[2]), sys.argv[3]
TH = {"ab": dict(main="#00488C", hi="#FFDB00", bg="#EEF4FA", name="올바른종합환경"),
      "im": dict(main="#0B57E3", hi="#CFE6FF", bg="#EEF5FF", name="아이엠클리닝")}[cfg["brand"]]
cache = pathlib.Path(tempfile.gettempdir()) / "blog-fonts"; cache.mkdir(exist_ok=True)
def font(n, u):
    p = cache / n
    if not p.exists(): p.write_bytes(urllib.request.urlopen(u, timeout=30).read())
    return p.as_uri()
J = font("info_jalnan.woff", "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_four@1.2/JalnanOTF00.woff")
P = font("info_pre.woff2", "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/woff2/Pretendard-SemiBold.woff2")
def pic(p, w, h):
    im = ImageOps.exif_transpose(Image.open(src / p["file"])).convert("RGB"); W, H = im.size
    if "crop" in p: x0, y0, x1, y1 = p["crop"]; im = im.crop((int(x0*W), int(y0*H), int(x1*W), int(y1*H)))
    im = ImageOps.fit(im, (w, h), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
LB = cfg.get("labels", ["세척 전", "세척 후"])  # 같은 자리 전후 사진이 아니면 "labels"로 사실에 맞게 적는다
br = lambda s: s.replace("|", "<br>")
ba = "".join(f'<figure><img src="{pic(p,512,400)}"><b class="{c}">{t}</b></figure>' for p, c, t in ((cfg["before"], "", LB[0]), (cfg["after"], "a", LB[1])))
cards = "".join(f'<div class="c"><img src="{pic(c,490,320)}"><i>{n}</i><h3>{br(c["title"])}</h3><p>{br(c["text"])}</p></div>' for n, c in enumerate(cfg["cards"], 1))
html = f"""<meta charset=utf8><style>
@font-face{{font-family:J;src:url({J})}}@font-face{{font-family:P;src:url({P})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;background:{TH['bg']};font-family:P;word-break:keep-all;letter-spacing:-.02em;color:#17212E}}
header{{background:{TH['main']};color:#fff;padding:56px 40px 48px;text-align:center}}
header span{{display:inline-block;background:{TH['hi']};color:#0B2545;font:400 34px/1 J;padding:21px 26px 15px;border-radius:10px}}
h1{{font:400 74px/1.25 J;margin-top:26px}}h1 em{{font-style:normal;color:{TH['hi']}}}
.ba{{display:flex;gap:16px;padding:0 20px;background:linear-gradient({TH['main']} 50%,transparent 50%)}}
figure{{position:relative;flex:1}}figure img{{width:100%;display:block;border-radius:18px}}
figure b{{position:absolute;left:18px;top:18px;font:400 38px/1 J;background:#263238;color:#fff;padding:19px 22px 13px;border-radius:10px}}figure b.a{{background:{TH['hi']};color:#0B2545}}
.cap{{text-align:center;font-size:36px;padding:22px 0 34px}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:0 20px}}
.c{{position:relative;background:#fff;border-radius:20px;overflow:hidden;padding-bottom:32px;text-align:center}}.c img{{width:100%;display:block}}
i{{position:absolute;left:16px;top:16px;width:64px;height:64px;border-radius:50%;background:{TH['main']};color:#fff;font:normal 36px/72px J}}
h3{{font:400 46px/1.25 J;color:{TH['main']};margin:26px 0 14px}}p{{font-size:36px;line-height:1.4}}
footer{{margin-top:26px;background:{TH['main']};color:#fff;text-align:center;padding:38px 30px;font:40px/1.45 J}}footer em{{font-style:normal;color:{TH['hi']}}}
</style><header><span>{TH['name']}</span><h1>{br(cfg['title']).replace('[','<em>').replace(']','</em>')}</h1></header>
<div class=ba>{ba}</div><div class=cap>{cfg['caption']}</div><div class=g>{cards}</div>
<footer>{br(cfg['foot']).replace('[','<em>').replace(']','</em>')}</footer>"""
t = pathlib.Path(tempfile.mkdtemp()); (t / "i.html").write_text(html, encoding="utf8")
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1000}}}});
await p.goto('{(t/'i.html').as_uri()}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{t}/i.png',fullPage:true}});await b.close()}})()"""
(t / "r.js").write_text(js); root = subprocess.check_output(["npm", "root", "-g"], text=True).strip()
subprocess.run(["node", str(t / "r.js")], check=True, env={**__import__("os").environ, "NODE_PATH": root})
im = Image.open(t / "i.png").convert("RGB"); data = encode(im, 420, 90)[0]; open(out, "wb").write(data); print(out, im.size, len(data)//1024, "KB")
