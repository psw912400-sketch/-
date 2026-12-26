#!/usr/bin/env python3
"""작업 순서 그림(1080 폭, 사진+번호 목록).  사용법: render_steps.py 설정.json 사진폴더 출력.jpg
설정: brand, title("줄|[강조]"), steps[{file,crop,title,text}], foot"""
import base64, io, json, os, pathlib, subprocess, sys, tempfile
from PIL import Image, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
c, src, out = json.load(open(sys.argv[1], encoding="utf8")), pathlib.Path(sys.argv[2]), sys.argv[3]
M, H, G = {"ab": ("#00488C", "#FFDB00", "#EEF4FA"), "im": ("#0B57E3", "#CFE6FF", "#EEF5FF")}[c["brand"]]
F = pathlib.Path(tempfile.gettempdir()) / "blog-fonts"   # render_info.py가 받아 둔 글꼴
J, P = (F / "info_jalnan.woff").as_uri(), (F / "info_pre.woff2").as_uri()
em = lambda s: s.replace("|", "<br>").replace("[", "<em>").replace("]", "</em>")
def pic(s):
    im = Image.open(src / s["file"]).convert("RGB"); w, h = im.size; k = s.get("crop", [0, 0, 1, 1])
    im = ImageOps.fit(im.crop((int(k[0]*w), int(k[1]*h), int(k[2]*w), int(k[3]*h))), (400, 280), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
li = "".join(f'<div class=s><img src="{pic(s)}"><i>{n}</i><div><h2>{s["title"]}</h2><p>{em(s["text"])}</p></div></div>' for n, s in enumerate(c["steps"], 1))
h = f"""<meta charset=utf8><style>@font-face{{font-family:J;src:url({J})}}@font-face{{font-family:P;src:url({P})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;background:{G};font-family:P;color:#17212E;word-break:keep-all;letter-spacing:-.02em}}em{{font-style:normal;color:{H}}}
header,footer{{background:{M};color:#fff;text-align:center;font:400 70px/1.25 J;padding:52px 30px 40px}}footer{{font-size:40px;line-height:1.4;padding:34px 20px 28px;margin-top:24px}}
.s{{position:relative;display:flex;align-items:center;background:#fff;border-radius:20px;overflow:hidden;margin:22px 20px 0}}.s img{{width:400px;height:280px;display:block}}.s>div{{flex:1;padding:0 24px 0 36px}}
i{{position:absolute;left:16px;top:16px;width:72px;height:72px;border-radius:50%;background:{M};color:#fff;font:normal 40px/80px J;text-align:center}}h2{{font:400 50px/1.2 J;color:{M};margin-bottom:16px}}p{{font-size:38px;line-height:1.4}}</style>
<header>{em(c['title'])}</header>{li}<footer>{em(c['foot'])}</footer>"""
d = pathlib.Path(tempfile.mkdtemp()); (d / "i.html").write_text(h, encoding="utf8")
(d / "r.js").write_text(f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:900}}}});await p.goto('{(d/'i.html').as_uri()}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{d}/i.png',fullPage:true}});await b.close()}})()")
subprocess.run(["node", str(d / "r.js")], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
im = Image.open(d / "i.png").convert("RGB"); b = encode(im, 400, 90)[0]; open(out, "wb").write(b); print(out, im.size, len(b) // 1024, "KB")
