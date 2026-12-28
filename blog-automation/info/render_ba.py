#!/usr/bin/env python3
"""세척 전후 비교 사진 1장(가로)을 만든다.
사용법: render_ba.py 전.jpg 왼,위,오른,아래 후.jpg 왼,위,오른,아래 출력.jpg [ab]  (자르기는 0~1 비율, 마지막 값은 로고)"""
import os, pathlib, sys
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
from caption import LOGOS, font
f1, c1, f2, c2, out = sys.argv[1:6]; logo = sys.argv[6] if len(sys.argv) > 6 else None
def half(f, c, text, lg):
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    im = im.crop([round(float(v) * s) for v, s in zip(c.split(","), im.size * 2)])
    im = ImageOps.fit(im, (595, 672), Image.LANCZOS)
    d = ImageDraw.Draw(im); F = font(46); words = text.split()  # 글꼴에 빈칸 글자가 없어 낱말마다 따로 쓴다
    box = [d.textbbox((0, 0), w, font=F) for w in words]; top = min(v[1] for v in box); h = max(v[3] for v in box) - top
    W = sum(v[2] - v[0] for v in box) + 14 * (len(words) - 1)
    d.rounded_rectangle((16, 16, 16 + W + 40, 16 + h + 32), 12, fill=(24, 34, 50)); x = 36
    for w, v in zip(words, box): d.text((x - v[0], 32 - top), w, font=F, fill="white"); x += v[2] - v[0] + 14
    if lg:  # 배경이 복잡해도 보이도록 흰 바탕 위에 얹는다
        g = Image.open(LOGOS[lg]).convert("RGBA"); g = g.resize((190, round(g.height * 190 / g.width)), Image.LANCZOS)
        X, Y = 595 - 190 - 26, 672 - g.height - 24
        d.rounded_rectangle((X - 12, Y - 10, X + 202, Y + g.height + 10), 12, fill="white"); im.paste(g, (X, Y), g)
    return im
cv = Image.new("RGB", (1200, 672), "white")
cv.paste(half(f1, c1, os.environ.get("WORD", "세척") + " 전", None), (0, 0)); cv.paste(half(f2, c2, os.environ.get("WORD", "세척") + " 후", logo), (605, 0))
d, q = encode(cv, 230, 92); open(out, "wb").write(d); print(out, cv.size, len(d) // 1024, "KB", q)
