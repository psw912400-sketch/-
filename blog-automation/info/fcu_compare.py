#!/usr/bin/env python3
"""FCU와 시스템에어컨 비교 그림(아이엠클리닝, 1080 폭).  사용법: fcu_compare.py 출력.jpg"""
import pathlib, subprocess, sys, tempfile, os
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
F = pathlib.Path(tempfile.gettempdir()) / "blog-fonts"   # render_info.py가 받아 둔 글꼴
J, P = (F / "info_jalnan.woff").as_uri(), (F / "info_pre.woff2").as_uri()
unit = lambda y: f'<rect x="150" y="{y}" width="200" height="56" rx="12" fill="#fff" stroke="#17212E" stroke-width="6"/><path d="M175 {y+38}h150" stroke="#17212E" stroke-width="6"/><path d="M190 {y+78}l-18 34M250 {y+78}v38M310 {y+78}l18 34" stroke="#0B57E3" stroke-width="8" stroke-linecap="round"/>'
t = lambda x, y, s, z=34: f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle" fill="#17212E">{s}</text>'
fcu = f'<svg viewBox="0 0 500 420">{unit(60)}{t(250,36,"사무실 실내기")}<path d="M210 300V176M290 176V300" stroke="#0B57E3" stroke-width="0"/><path d="M110 330V88h40M390 330V88h-40" fill="none" stroke-width="12" stroke="#2E9BE6"/><path d="M390 330V88h-40" fill="none" stroke-width="12" stroke="#E8663C"/><rect x="70" y="300" width="360" height="92" rx="14" fill="#17212E"/><text x="250" y="358" font-size="36" text-anchor="middle" fill="#fff">건물 기계실</text>{t(250,252,"찬물·따뜻한 물",32)}</svg>'
sysa = f'<svg viewBox="0 0 500 420">{unit(60)}{t(250,36,"사무실 실내기")}<path d="M390 300V88h-40" fill="none" stroke-width="12" stroke="#7A8798"/><rect x="290" y="270" width="170" height="122" rx="14" fill="#fff" stroke="#17212E" stroke-width="6"/><circle cx="375" cy="331" r="42" fill="none" stroke="#17212E" stroke-width="6"/><path d="M375 331l0-36M375 331l31 18M375 331l-31 18" stroke="#17212E" stroke-width="8" stroke-linecap="round"/>{t(165,342,"실외기")}{t(165,252,"냉매",32)}</svg>'
rows = [("냉난방 방식", "건물에서 보낸<br>물을 사용", "실외기와 이어져<br>냉매를 사용"), ("먼저 물어볼 곳", "건물 관리사무소", "사무실 관리 담당자"), ("청소할 부품", "필터·송풍팬<br>냉각핀·물받이판", "필터·송풍팬<br>냉각핀·물받이판")]
h = f"""<meta charset=utf8><style>@font-face{{font-family:J;src:url({J})}}@font-face{{font-family:P;src:url({P})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;background:#EEF5FF;font-family:P;color:#17212E;word-break:keep-all;letter-spacing:-.02em;text-align:center}}
header{{background:#0B57E3;color:#fff;padding:52px 30px 42px;font:400 66px/1.25 J}}em{{font-style:normal;color:#CFE6FF}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:24px 20px 0}}.c{{background:#fff;border-radius:20px;padding:30px 12px 18px}}h2{{font:400 48px/1.2 J;color:#0B57E3;margin-bottom:22px}}svg{{width:100%;font-family:P}}
.r{{margin:20px 20px 0;background:#fff;border-radius:20px;overflow:hidden}}.r b{{display:block;background:#CFE6FF;font:400 38px/1 J;padding:20px 0 14px}}.r div{{display:grid;grid-template-columns:1fr 1fr}}.r p{{font-size:38px;line-height:1.4;padding:22px 8px}}.r p+p{{border-left:3px solid #CFE6FF}}
footer{{margin-top:24px;background:#0B57E3;color:#fff;font:400 40px/1.4 J;padding:34px 20px 28px}}</style>
<header>겉모습은 비슷해도<br><em>냉난방 방식이 다릅니다</em></header><div class=g><div class=c><h2>FCU</h2>{fcu}</div><div class=c><h2>시스템에어컨</h2>{sysa}</div></div>
{''.join(f'<div class=r><b>{a}</b><div><p>{x}</p><p>{y}</p></div></div>' for a, x, y in rows)}<footer>실내기 안쪽 청소는 <em>둘 다 필요합니다</em></footer>"""
d = pathlib.Path(tempfile.mkdtemp()); (d / "i.html").write_text(h, encoding="utf8")
(d / "r.js").write_text(f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:900}}}});await p.goto('{(d/'i.html').as_uri()}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{d}/i.png',fullPage:true}});await b.close()}})()")
subprocess.run(["node", str(d / "r.js")], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
im = Image.open(d / "i.png").convert("RGB"); b = encode(im, 380, 90)[0]; open(sys.argv[1], "wb").write(b); print(sys.argv[1], im.size, len(b) // 1024, "KB")
