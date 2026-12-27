"""아이엠클리닝 홈페이지 사진 준비. 사용: python3 images.py 원본폴더 출력폴더 (메타데이터는 저장하지 않음)"""
import sys, pathlib
from PIL import Image, ImageEnhance, ImageOps
S, O = map(pathlib.Path, sys.argv[1:3]); O.mkdir(parents=True, exist_ok=True)
# 이름: (원본, 자를 범위 비율, 폭, 밝기)
for n, (f, (a, b, c, d), w, br) in {
    "hero": ("im_W015", (0, .02, 1, .88), 2000, 1.12), "hero-m": ("im_W015", (.22, .02, .8, .9), 1000, 1.12),
    "aircon": ("im_E007", (.02, 0, .8, 1), 1300, 1.04), "ceiling": ("R041", (0, .03, .8, 1), 1100, 1.05), "wax": ("W032", (0, .12, 1, 1), 1400, 1.04), "shine": ("T002", (.02, .04, 1, .95), 1100, 1.05),
    "carpet": ("N111", (.02, 0, 1, 1), 1300, 1.04), "sofa": ("N042", (0, 0, .95, .98), 1100, 1.06), "team": ("Y101", (.05, 0, .76, 1), 900, 1.08),
    "before": ("N071", (.22, .32, .655, .755), 1200, 1.1), "after": ("N085", (.19, .31, .625, .745), 1200, 1.1)}.items():
    i = Image.open(S / f"{f}.jpg").convert("RGB"); W, H = i.size; i = i.crop((int(a * W), int(b * H), int(c * W), int(d * H)))
    if i.width > w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    ImageEnhance.Brightness(i).enhance(br).save(O / f"{n}.jpg", quality=80, optimize=True, progressive=True)
og = ImageOps.fit(Image.open(O / "hero.jpg"), (1200, 630)); og.save(O / "og.jpg", quality=82)
