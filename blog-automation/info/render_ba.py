#!/usr/bin/env python3
"""세척 전후 비교 사진 1장(가로)을 만든다.
사용법: render_ba.py 전.jpg 왼,위,오른,아래 후.jpg 왼,위,오른,아래 출력.jpg [ab]  (자르기는 0~1 비율, 마지막 값은 로고)"""
import pathlib, sys
from PIL import Image, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
from caption import caption
f1, c1, f2, c2, out = sys.argv[1:6]; logo = sys.argv[6] if len(sys.argv) > 6 else None
def half(f, c, text, lg):
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    im = im.crop([round(float(v) * s) for v, s in zip(c.split(","), im.size * 2)])
    big = ImageOps.fit(im, (720, 813), Image.LANCZOS)
    return caption(big, text, "tl", lg).convert("RGB").resize((595, 672), Image.LANCZOS)
cv = Image.new("RGB", (1200, 672), "white")
cv.paste(half(f1, c1, "세척 전", None), (0, 0)); cv.paste(half(f2, c2, "세척 후", logo), (605, 0))
d, q = encode(cv, 230, 92); open(out, "wb").write(d); print(out, cv.size, len(d) // 1024, "KB", q)
