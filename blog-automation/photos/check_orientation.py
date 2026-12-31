#!/usr/bin/env python3
"""전달 ZIP 안의 사진을 번호와 함께 한 장으로 모아, 누운 사진이 없는지 눈으로 확인한다.
사용법: check_orientation.py 출력.jpg 글.zip [글2.zip …]
회전 정보(EXIF)가 남은 사진은 따로 알려준다. 양동이·부품 근접 사진은 특히 주의해서 본다."""
import io, sys, zipfile
from PIL import Image, ImageDraw, ImageFont
out, *zips = sys.argv[1:]; L = []
for k, f in enumerate(zips, 1):
    z = zipfile.ZipFile(f)
    for n in sorted(z.namelist()):
        if "/images/" in "/" + n and n.lower().endswith((".jpg", ".png")):
            a = Image.open(io.BytesIO(z.read(n)))
            if a.getexif().get(274) not in (None, 1): print("회전 정보 남음:", n)
            a = a.convert("RGB"); a.thumbnail((480, 360)); L.append((f"{k}-{n.split('/')[-1][:2]}", a))
W = Image.new("RGB", (2400, 365 * ((len(L) + 4) // 5)))
for i, (t, a) in enumerate(L):
    p = (i % 5 * 480, i // 5 * 365); W.paste(a, p)
    ImageDraw.Draw(W).text((p[0] + 190, p[1] + 4), t, fill="red", stroke_width=2, stroke_fill="white", font=ImageFont.load_default(30))
W.save(out); print(out, len(L), "장")
