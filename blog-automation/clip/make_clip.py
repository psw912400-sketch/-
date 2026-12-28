#!/usr/bin/env python3
"""현장 사진으로 네이버 클립용 세로 영상(1080x1920, 소리 없음)을 만든다.
사용법: make_clip.py 설정.json 사진폴더 출력.mp4   (출력 옆에 _표지.jpg도 만듦)
검색 목록에서는 아래쪽이 제목 글자에 가려지므로 자막은 모두 위쪽 띠에 둔다."""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageOps
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "photos"))
from caption import LOGOS, font
c, src, out = json.load(open(sys.argv[1], encoding="utf8")), pathlib.Path(sys.argv[2]), sys.argv[3]
main, hi, name = {"ab": ("#00488C", "#FFDB00", "올바른종합환경"), "im": ("#0B57E3", "#FFE45C", "아이엠클리닝")}[c["brand"]]
LB = c.get("labels", ["세척 전", "세척 후"])
W, H, TOP, FPS, FADE = 1080, 1920, 520, 30, 9


def text(d, y, t, size, fill, cx=W / 2, mw=960):  # 글꼴에 빈칸이 없어 낱말마다 그린다
    while True:
        f = font(size); ws = [(w, d.textbbox((0, 0), w, font=f)) for w in t.split()]; g = round(size * .28)
        tw = sum(b[2] - b[0] for _, b in ws) + g * (len(ws) - 1)
        if tw <= mw: break
        size -= 2
    a, z = min(b[1] for _, b in ws), max(b[3] for _, b in ws); x = cx - tw / 2
    for w, b in ws: d.text((x - b[0], y - (a + z) / 2), w, font=f, fill=fill); x += b[2] - b[0] + g
    return tw


def load(p, w, h, m=1.12):  # 확대 여유(m)를 두고 자름
    im = ImageOps.exif_transpose(Image.open(src / p["file"])).convert("RGB")
    if "crop" in p: im = im.crop([round(v * z) for v, z in zip(p["crop"], im.size * 2)])  # 0~1 비율
    return ImageOps.fit(im, (round(w * m), round(h * m)), Image.LANCZOS, centering=p.get("at", [.5, .5]))


def zoom(im, w, h, t, rev):  # t 0~1, 천천히 확대(또는 축소)
    k = 1.12 - .12 * ((1 - t) if rev else t); vw, vh = w * k, h * k
    x, y = (im.width - vw) / 2, (im.height - vh) / 2
    return im.transform((w, h), Image.AFFINE, (k, 0, x, 0, k, y), Image.BICUBIC)


def badge(im, y, t, bg, fg):
    d = ImageDraw.Draw(im); d.rounded_rectangle((40, y, 330, y + 104), 18, fill=bg); text(d, y + 52, t, 64, fg, 185, 260)


def scene(s, i):
    n = round(s["sec"] * FPS); base = Image.new("RGB", (W, H), main); d = ImageDraw.Draw(base)
    if s.get("end"):
        lg = Image.open(LOGOS[c["brand"]]).convert("RGBA"); lg = lg.resize((620, round(lg.height * 620 / lg.width)), Image.LANCZOS)
        d.rounded_rectangle((170, 420, 910, 420 + lg.height + 100), 30, fill="white"); base.paste(lg, (230, 470), lg)
        for y, t, z, f in s["lines"]: text(d, y, t, z, hi if f else "white")
        d.rounded_rectangle((110, 1210, 970, 1390), 34, fill="white"); text(d, 1300, c["tel"], 104, main, mw=780)
        for _ in range(n): yield base
        return
    text(d, 130, name, 46, "white"); text(d, 262, s["t1"], 100, "white"); text(d, 400, s["t2"], 116, hi)
    P = s["photo"]
    if len(P) == 2:
        h = (H - TOP - 12) // 2; A = [load(p, W, h) for p in P]
        for k in range(n):
            f = base.copy()
            for j, a in enumerate(A): f.paste(zoom(a, W, h, k / n, False), (0, TOP + j * (h + 12)))
            badge(f, TOP + 36, LB[0], "#263238", "white"); badge(f, TOP + h + 48, LB[1], hi, "#0B2545"); yield f
    else:
        a = load(P[0], W, H - TOP)
        for k in range(n): f = base.copy(); f.paste(zoom(a, W, H - TOP, k / n, i % 2), (0, TOP)); yield f


ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
    "-shortest", "-map_metadata", "-1", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
prev = None; total = 0
for i, s in enumerate(c["scenes"]):
    for k, f in enumerate(scene(s, i)):
        if i == 0 and k == 0: f.save(out.rsplit(".", 1)[0] + "_표지.jpg", quality=92)
        if prev and k < FADE: g = Image.blend(prev, f, (k + 1) / (FADE + 1))
        else: g = f
        ff.stdin.write(g.tobytes()); total += 1
    prev = f.copy()
ff.stdin.close(); assert ff.wait() == 0; print(out, total / FPS, "초")
