#!/usr/bin/env python3
"""검색 결과 사진 줄(파노라마)에서 글자가 읽히는 가로형 전후 효과 이미지(1200x900)를 만든다.
사용법: render_strip.py 설정.json 사진폴더 출력.jpg [full]   설정: {"brand","strip":{"title":"흰 글자 [강조 글자]","foot":""},"before","after"}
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
    a = ImageOps.fit(a, (505, H), Image.LANCZOS); m = Image.new("L", a.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 504, H - 1), 20, fill=255); im.paste(a, (x, Y), m)


def parts(t): return [(x.strip("[]"), hi if x[0] == "[" else "white") for x in re.findall(r"\[.+?\]|[^\[\]]+", t) if x.strip()]


s = c["strip"]; full = len(sys.argv) > 4 and sys.argv[4] == "full"  # full: 세로형과 같은 제목·네 가지 효과를 넣은 판
if full:
    im.paste("#EEF4FA" if c["brand"] == "ab" else "#EEF5FF", (0, 420, 1200, 800))
    text(52, [(name, hi)], 40); text(168, parts(c["title"].replace("|", " ")), 84, (92, 1108))
    H, Y, top = 300, 232, 548
    for k, q_ in enumerate(c["cards"]):
        x, y = 90 + k % 2 * 515, top + k // 2 * 118
        d.rounded_rectangle((x, y, x + 505, y + 108), 18, fill="white"); d.ellipse((x + 18, y + 19, x + 88, y + 89), fill=main)
        text(y + 54, [(str(k + 1), "white")], 44, (x + 18, x + 88)); text(y + 54, [(q_["title"], main)], 68, (x + 98, x + 495))
else:
    text(58, [(name, hi)], 44); text(190, parts(s["title"]), 104); H, Y = 510, 270
LB = c.get("labels", ["세척 전", "세척 후"])  # 같은 자리 전후 사진이 아니면 "labels"로 사실에 맞게 적는다
for p, x, t, bg, fg in ((c["before"], 90, "전", "#263238", "white"), (c["after"], 605, "후", hi, "#0B2545")):
    pic(p, x)
    if full: d.rounded_rectangle((x + 14, Y + H - 96, x + 244, Y + H - 14), 14, fill=bg); text(Y + H - 55, [(LB[t == "후"], fg)], 58, (x + 14, x + 244))
    else: d.rounded_rectangle((x + 168, 650, x + 337, 764), 18, fill=bg); text(707, [(t, fg)], 88, (x, x + 505))
text(850, parts(c["foot"].replace("|", " ")) if full else [(s["foot"], "white")], 42)
data, q = encode(im, 230, 92); open(out, "wb").write(data); print(out, im.size, len(data) // 1024, "KB", q)
