#!/usr/bin/env python3
"""검색 결과 사진 줄(파노라마)에서 글자가 읽히는 가로형 전후 효과 이미지(1200x900)를 만든다.
사용법: render_strip.py 설정.json 사진폴더 출력.jpg   설정: {"brand","strip":{"title":"흰 글자 [강조 글자]","foot":""},"before","after"}
네이버는 4:3 사진의 가운데 1030x687만 보여준다(2026-12 확인). 중요한 내용은 모두 그 안(x 85~1115, y 107~793)에 둔다."""
import json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "photos"))
from optimize import encode
from caption import font
c, src, out = json.load(open(sys.argv[1], encoding="utf8")), pathlib.Path(sys.argv[2]), sys.argv[3]
main, hi, name = {"ab": ("#00488C", "#FFDB00", "올바른종합환경"), "im": ("#0B57E3", "#CFE6FF", "아이엠클리닝")}[c["brand"]]
im = Image.new("RGB", (1200, 900), main); d = ImageDraw.Draw(im)


def text(y, parts, size, box=(100, 1100)):  # y는 글자 가운데. 글꼴에 빈칸이 없어 낱말마다 그림
    while True:
        f = font(size); gap = round(size * .28)
        ws = [(w, col, d.textbbox((0, 0), w, font=f)) for t, col in parts for w in t.split()]
        W = sum(b[2] - b[0] for *_, b in ws) + gap * (len(ws) - 1)
        if W <= box[1] - box[0]: break
        size -= 2
    top, bot = min(b[1] for *_, b in ws), max(b[3] for *_, b in ws); x = (box[0] + box[1] - W) / 2
    for w, col, b in ws:
        d.text((x - b[0], y - (top + bot) / 2), w, font=f, fill=col); x += b[2] - b[0] + gap


def pic(p, x):
    a = ImageOps.exif_transpose(Image.open(src / p["file"])).convert("RGB")
    if "crop" in p: a = a.crop([round(v * s) for v, s in zip(p["crop"], a.size * 2)])
    a = ImageOps.fit(a, (505, 510), Image.LANCZOS); m = Image.new("L", a.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 504, 509), 20, fill=255); im.paste(a, (x, 270), m)


text(58, [(name, hi)], 44)
s = c["strip"]; text(190, [(t.strip("[]"), hi if t[0] == "[" else "white") for t in re.findall(r"\[.+?\]|[^\[\]]+", s["title"]) if t.strip()], 104)
for p, x, t, bg, fg in ((c["before"], 90, "전", "#263238", "white"), (c["after"], 605, "후", hi, "#0B2545")):
    pic(p, x); d.rounded_rectangle((x + 168, 650, x + 337, 764), 18, fill=bg); text(707, [(t, fg)], 88, (x, x + 505))
text(845, [(s["foot"], "white")], 42)
data, q = encode(im, 230, 92); open(out, "wb").write(data); print(out, im.size, len(data) // 1024, "KB", q)
