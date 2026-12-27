#!/usr/bin/env python3
"""썸네일 시안 6종(1080x1080). 사용법: styles.py 설정.json 사진폴더 출력폴더 [A B ...]
설정: brand(ab|im), t1(첫 줄), t2(강조 줄), sub(짧은 부제), tel, main, detail, l, r (사진 = [파일, "x% y%", 확대]), ltag, rtag
네이버 검색 칸에서 가장자리 약 6%가 잘리므로 글자는 모두 90px 이상 안쪽에 둔다. 전후 표시는 같은 자리 사진일 때만 쓴다."""
import html, json, pathlib, subprocess, sys, tempfile, urllib.request, concurrent.futures as cf
from PIL import Image, ImageFont, ImageOps
c = json.load(open(sys.argv[1], encoding="utf8")); src, out = map(pathlib.Path, sys.argv[2:4]); out.mkdir(exist_ok=True, parents=True)
G = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {  # 설정의 "font" 이름: 파일, 주소, 굵기, 자간(em), 제목 최대 크기 배율
    "jalnan": ("jalnan.woff", "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_four@1.2/JalnanOTF00.woff", 400, -.05, 1),
    "blackhan": ("blackhan.ttf", G + "blackhansans/BlackHanSans-Regular.ttf", 400, -.02, 1.14),
    "gmarket": ("gmarket.woff", "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_2001@1.1/GmarketSansBold.woff", 400, -.05, 1),
    "noto": ("noto.ttf", G + "notosanskr/NotoSansKR%5Bwght%5D.ttf", 900, -.05, 1),
    "bagel": ("bagel.ttf", G + "bagelfatone/BagelFatOne-Regular.ttf", 400, -.02, 1.08),
    "dohyeon": ("dohyeon.ttf", G + "dohyeon/DoHyeon-Regular.ttf", 400, -.01, 1.16),
    "nanum": ("nanum.ttf", G + "nanumgothic/NanumGothic-ExtraBold.ttf", 400, -.05, .98),
    "gothica1": ("gothica1.ttf", G + "gothica1/GothicA1-Black.ttf", 400, -.05, .94),
    "plex": ("plex.ttf", G + "ibmplexsanskr/IBMPlexSansKR-Bold.ttf", 400, -.04, 1),
    "jua": ("jua.ttf", G + "jua/Jua-Regular.ttf", 400, -.02, 1.12),
}
FN = c.get("font", "blackhan" if c["brand"] == "ab" else "jalnan"); ff, url, WT, LS, UP = FONTS[FN]  # 올바른 제목은 검은고딕(사용자 선택)
WS = -.1 if FN in ("blackhan", "dohyeon", "jua") else 0  # 낱말 사이가 넓은 글꼴
FONT = pathlib.Path(tempfile.gettempdir()) / "thumb-fonts" / ff; FONT.parent.mkdir(exist_ok=True)
if not FONT.exists(): FONT.write_bytes(urllib.request.urlopen(url, timeout=60).read())
F2 = c.get("font2", "gmarket" if FN == "blackhan" else FN); ff2, url2, WT2, LS2, _ = FONTS[F2]  # 업체명, 전화번호, 부제
FONT2 = FONT.parent / ff2
if not FONT2.exists(): FONT2.write_bytes(urllib.request.urlopen(url2, timeout=60).read())
_f = ImageFont.truetype(str(FONT), 200)
if WT == 900: _f.set_variation_by_axes([900])
ab = c["brand"] == "ab"
M, HI, DK, NAME = ("#00488C", "#FFDB00", "#0B2545", "올바른종합환경") if ab else ("#0B57E3", "#FFFFFF", "#0A1020", "아이엠클리닝")
PALE = "#FFDB00" if ab else "#E6F0FF"; e = html.escape
T1, T2, SUB, TEL = (e(c[k]) for k in ("t1", "t2", "sub", "tel"))
DESC = e(c.get("desc", "")); UPY = 70 if DESC else 0  # C 디자인 제목 아래 설명 한 줄(선택). 있으면 제목을 위로 올린다
tmp = pathlib.Path(tempfile.mkdtemp())


def photo(k, style):
    f, pos, z = c[k]; p = tmp / f"{k}.jpg"
    if not p.exists():
        im = ImageOps.exif_transpose(Image.open(src / f)).convert("RGB"); im.thumbnail((2200, 2200)); im.save(p, quality=93)
    return f'<div style="position:absolute;overflow:hidden;{style}"><img src="{p.as_uri()}" style="width:100%;height:100%;object-fit:cover;object-position:{pos};transform:scale({z});transform-origin:{pos}"></div>'


def box(style, inner=""): return f'<div style="position:absolute;{style}">{inner}</div>'


def fit(t, w, mx): t = html.unescape(t); return min(int(mx * UP), int(w / (_f.getlength(t.replace(" ", "")) / 200 + (.3 + WS) * t.count(" ") + LS * len(t))))  # 실제 글자 폭으로 한 줄에 맞춤


def line(t, y, w, mx, col, x="left:96px", extra=""): return box(f"{x};top:{y}px;font-size:{fit(t, w, mx)}px;color:{col};line-height:1;font-family:R;font-weight:{WT};letter-spacing:{LS}em;word-spacing:{WS}em;{extra}", t)


C = "left:0;right:0;text-align:center"
pill = lambda y, bg, fg, x=C, s=44, t=NAME: box(f"{x};top:{y}px", f'<span style="display:inline-block;background:{bg};color:{fg};font-size:{s}px;line-height:1;padding:17px 28px 13px;border-radius:14px">{t}</span>')
D = {
    # A 큰 글자: 사진 전체 + 아래 띠
    "A": lambda: photo("main", "inset:0") + box(f"left:0;right:0;top:300px;bottom:0;background:linear-gradient(transparent,{DK}E8 50%)")
    + pill(100, PALE if ab else M, DK if ab else "#fff", "left:96px") + line(T1, 596, 830, 150, "#fff") + line(T2, 740, 830, 172, HI if ab else "#7DB8FF")
    + box("left:96px;top:940px;font-size:48px;line-height:1;color:#fff", SUB),
    # B 좌우 비교
    "B": lambda: box(f"inset:0;background:{M}") + line(T1 + " " + T2, 118, 840, 130, "#fff", C) + box(f"{C};top:252px;font-size:52px;line-height:1;color:{'#FFDB00' if ab else '#CFE6FF'}", SUB)
    + photo("l", "left:0;width:534px;top:346px;height:560px") + photo("r", "left:546px;right:0;top:346px;height:560px")
    + pill(790, "#263238", "#fff", "left:0;width:534px;text-align:center", 60, e(c["ltag"])) + pill(790, PALE if ab else "#fff", DK if ab else M, "left:546px;right:0;text-align:center", 60, e(c["rtag"]))
    + box(f"{C};top:942px;font-size:48px;line-height:1;color:#fff", NAME),
    # C 사선
    "C": lambda: photo("main", f"left:0;right:0;top:0;height:{700 - UPY}px") + box(f"inset:0;background:{HI if ab else DK};clip-path:polygon(0 {640 - UPY}px,100% {470 - UPY}px,100% 100%,0 100%)")
    + box(f"inset:0;background:{M};clip-path:polygon(0 {668 - UPY}px,100% {498 - UPY}px,100% 100%,0 100%)") + line(T1, 664 - UPY, 800, 116, "#fff") + line(T2, 784 - UPY, 860, 148, HI)
    + (box("left:96px;top:868px;font-size:50px;line-height:1;color:#fff", DESC) if DESC else "")
    + box("left:96px;top:962px;font-size:42px;line-height:1;color:#fff", NAME) + box("right:96px;top:962px;font-size:42px;line-height:1;color:#fff", TEL),
    # D 액자
    "D": lambda: box(f"inset:0;background:{M}") + photo("main", "left:84px;right:84px;top:84px;height:590px;border-radius:30px")
    + box(f"left:140px;right:140px;top:596px;height:128px;border-radius:64px;background:{PALE if ab else '#fff'}") + line(T1, 660, 640, 84, DK if ab else M, C, "transform:translateY(-46%)")
    + line(T2, 768, 860, 160, "#fff", C) + box(f"{C};top:948px;font-size:44px;line-height:1;color:{'#FFDB00' if ab else '#CFE6FF'}", SUB),
    # E 확대 동그라미
    "E": lambda: photo("main", "left:0;right:0;top:0;height:720px") + photo("detail", f"right:70px;top:330px;width:420px;height:420px;border-radius:50%;border:16px solid {HI if ab else M};box-sizing:border-box")
    + box("left:0;right:0;top:720px;bottom:0;background:#fff;z-index:-1") + pill(100, M, "#fff", "left:96px")
    + line(T1, 776, 640, 96, DK) + line(T2, 884, 888, 128, M),
    # F 밝은 바탕, 큰 질문
    "F": lambda: box(f"inset:0;background:{PALE}") + pill(92, M, "#fff", C) + line(T1, 206, 880, 140, DK, C) + line(T2, 354, 880, 176, M, C)
    + photo("main", "left:84px;right:84px;top:556px;height:350px;border-radius:30px") + box(f"{C};top:940px;font-size:50px;line-height:1;color:{DK}", SUB),
}


def make(k):
    h, png = tmp / f"{k}.html", tmp / f"{k}.png"
    h.write_text(f"<!doctype html><meta charset=utf-8><style>@font-face{{font-family:R;font-weight:100 900;src:url({FONT.as_uri()})}}@font-face{{font-family:S;font-weight:100 900;src:url({FONT2.as_uri()})}}*{{margin:0}}body{{width:1080px;height:1080px;position:relative;overflow:hidden;font-family:S;font-weight:{WT2};letter-spacing:{LS2}em;white-space:nowrap;background:#fff}}</style>" + D[k](), encoding="utf8")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={tmp / ('u' + k)}",
                    "--window-size=1080,1200", "--force-device-scale-factor=2", "--virtual-time-budget=3000", f"--screenshot={png}", h.as_uri()], check=True, capture_output=True)
    o = out / f"{c['brand']}_{k}{'_' + c['font'] if 'font' in c else ''}.jpg"; Image.open(png).convert("RGB").crop((0, 0, 2160, 2160)).resize((1080, 1080), Image.LANCZOS).save(o, quality=88, optimize=True, progressive=True); return o


SAVED = {"ab": "ABCDE", "im": "ABCE"}  # 사용자가 고른 디자인(A=1번 ... F=6번). 번호를 적지 않으면 이것만 만든다
for k in ("main", "detail", "l", "r"): photo(k, "")
with cf.ThreadPoolExecutor(3) as x: print(*x.map(make, sys.argv[4:] or SAVED[c['brand']]), sep="\n")
