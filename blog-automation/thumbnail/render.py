"""블로그 썸네일(1080x1080 JPG) 생성.
사용: python3 render.py 사진 출력.jpg --style a|b --title "윗줄|아랫줄" --sub "부제" [--pos "50% 40%"] [--zoom 1.0]
"""
import argparse, html, pathlib, subprocess, tempfile, urllib.request
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
CHROME = "/opt/pw-browsers/chromium"
FONT = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/woff2/Pretendard-%s.woff2"

p = argparse.ArgumentParser()
p.add_argument("photo"); p.add_argument("out")
p.add_argument("--style", choices="ab", default="a")
p.add_argument("--title", required=True); p.add_argument("--sub", default="")
p.add_argument("--pos", default="50% 50%"); p.add_argument("--zoom", type=float, default=1.0)
a = p.parse_args()

cache = pathlib.Path(tempfile.gettempdir()) / "thumb-fonts"; cache.mkdir(exist_ok=True)
for w in ("SemiBold", "ExtraBold"):
    f = cache / f"{w}.woff2"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(FONT % w).read())

CSS = {
 "a": """.ph{top:0;height:624px}.box{top:624px;height:456px;background:#0F2A4A;color:#fff;border-top:12px solid #FFC933;padding:32px 56px 0}
h1 b{color:#FFC933}.logo{top:36px;left:36px}""",
 "b": """.box{top:0;height:440px;background:#FFC933;color:#0F2A4A;padding:30px 56px 0}.ph{top:440px;height:640px}
.logo{bottom:36px;left:36px}""",
}[a.style]
l1, _, l2 = a.title.partition("|")
doc = f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:P;font-weight:600;src:url({(cache/'SemiBold.woff2').as_uri()})}}
@font-face{{font-family:P;font-weight:800;src:url({(cache/'ExtraBold.woff2').as_uri()})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1080px;position:relative;overflow:hidden;font-family:P;word-break:keep-all}}
.ph,.box{{position:absolute;left:0;width:1080px;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:cover;object-position:{a.pos};transform:scale({a.zoom});transform-origin:{a.pos}}}
h1{{font-size:134px;font-weight:800;line-height:1.14;letter-spacing:-.035em}}h1 b{{font-weight:800}}
p{{font-size:50px;font-weight:600;letter-spacing:-.02em;margin-top:14px}}
.logo{{position:absolute;background:#fff;padding:16px 24px;border-radius:10px}}.logo img{{display:block;width:330px}}
{CSS}</style>
<div class=ph><img src="{pathlib.Path(a.photo).resolve().as_uri()}"></div>
<div class=box><h1>{html.escape(l1)}<br><b>{html.escape(l2)}</b></h1><p>{html.escape(a.sub)}</p></div>
<div class=logo><img src="{(ROOT/'images/logo-horizontal.png').as_uri()}"></div>"""
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d/"t.html").write_text(doc, encoding="utf8")
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files",
        "--window-size=1080,1200", "--virtual-time-budget=4000", f"--screenshot={d/'t.png'}", (d/"t.html").as_uri()],
        check=True, capture_output=True)
    Image.open(d/"t.png").convert("RGB").crop((0, 0, 1080, 1080)).save(a.out, quality=92)
