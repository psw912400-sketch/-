#!/usr/bin/env python3
"""썸네일용 두 장 붙인 사진(1080x700의 2배). 사용법: duo.py 왼쪽.jpg x0,y0,x1 오른쪽.jpg x0,y0,x1 출력.jpg
x0,y0,x1은 자를 자리(0~1). 높이는 비율에 맞춰 정해진다. 만든 사진을 options.py 디자인 C에 넣는다."""
import sys
from PIL import Image, ImageDraw
W, H, S = 2160, 1400, 60  # S: 가운데 선이 기운 정도
def cut(f, k, w):
    im = Image.open(f).convert("RGB"); x0, y0, x1 = map(float, k.split(",")); a, b = x0 * im.width, x1 * im.width; h = (b - a) * H / w
    y = min(y0 * im.height, im.height - h); assert y >= 0, f"{f}: 폭을 {im.height * w / H / im.width:.2f} 이하로"
    return im.crop((round(a), round(y), round(b), round(y + h))).resize((w, H), Image.LANCZOS)
l, lk, r, rk, out = sys.argv[1:]; w = W // 2 + S
im = Image.new("RGB", (W, H)); im.paste(cut(r, rk, w), (W - w, 0)); m = Image.new("L", (w, H), 0); c = W // 2
ImageDraw.Draw(m).polygon([(0, 0), (c + S, 0), (c - S, H), (0, H)], fill=255); im.paste(cut(l, lk, w), (0, 0), m)
ImageDraw.Draw(im).polygon([(c + S - 9, 0), (c + S + 9, 0), (c - S + 9, H), (c - S - 9, H)], fill="white"); im.save(out, quality=94)
