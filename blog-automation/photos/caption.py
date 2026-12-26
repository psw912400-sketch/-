"""게시용 사진에 짧은 설명(왼쪽 위 기본)과 업체 로고(오른쪽 아래)를 넣습니다. 원본은 바꾸지 않습니다.

caption(im, "물받이판 세척 전", pos="tl"|"tr"|"bl", logo="ab"|"im"|None)
이미 로고가 찍힌 사진, 썸네일, 문의 배너에는 logo를 넣지 않습니다.
"""
import pathlib, tempfile, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_four@1.2/JalnanOTF00.woff"
LOGOS = {"ab": ROOT / "images/logo-horizontal.png",
         "im": ROOT / "blog-automation/banners/imcleaning_logo.png"}  # psw2322 예전 사진에 찍혀 있던 IMA 로고


def font(size):
    f = pathlib.Path(tempfile.gettempdir()) / "thumb-fonts/jalnan.woff"
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(urllib.request.urlopen(FONT).read())
    return ImageFont.truetype(str(f), size)


def caption(im, text="", pos="tl", logo=None):
    if text and logo and pos == "br":
        raise ValueError("설명과 로고가 오른쪽 아래에서 겹칩니다. pos를 tl, tr, bl 중에서 고르세요")
    im = im.convert("RGBA")
    w, h = im.size
    m = round(w * .025)
    layer = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(layer)
    if text:
        f = font(round(w * .042))
        # 이 글꼴에는 공백 글자가 없어 네모로 깨지므로 단어마다 따로 그림
        words, gap = text.split(), round(f.size * .3)
        boxes = [d.textbbox((0, 0), t, font=f) for t in words]
        y0, y1 = min(b[1] for b in boxes), max(b[3] for b in boxes)
        tw = sum(b[2] - b[0] for b in boxes) + gap * (len(words) - 1)
        px, py = round(w * .02), round(w * .015)
        bw, bh = tw + 2 * px, y1 - y0 + 2 * py
        x = m if pos[1] == "l" else w - m - bw
        y = m if pos[0] == "t" else h - m - bh
        d.rounded_rectangle([x, y, x + bw, y + bh], round(w * .01), fill=(12, 22, 40, 195))
        cx = x + px
        for t, b in zip(words, boxes):
            d.text((cx - b[0], y + py - y0), t, font=f, fill="white")
            cx += b[2] - b[0] + gap
    if logo:
        g = Image.open(LOGOS[logo]).convert("RGBA")
        g = g.resize((round(w * .13), round(w * .13 * g.height / g.width)), Image.LANCZOS)
        x, y, p = w - m - g.width, h - m - g.height, round(w * .008)
        st = ImageStat.Stat(im.crop((x, y, x + g.width, y + g.height)).convert("L"))
        if logo == "im" and (st.mean[0] < 125 or st.stddev[0] > 12):  # 카페트처럼 무늬가 있는 바탕도 포함
            d.rounded_rectangle([x - p, y - p, x + g.width + p, y + g.height + p], p, fill=(255, 255, 255, 225))  # 검은 글자가 묻히지 않게
        layer.alpha_composite(g, (x, y))
    return Image.alpha_composite(im, layer).convert("RGB")
