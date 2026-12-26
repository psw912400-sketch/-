#!/usr/bin/env python3
"""썸네일 사진 후보 비교표. 사용법: options.py 설정.json 사진폴더 출력폴더 디자인(C 등) 사진1.jpg[@x% y%] 사진2.jpg ...
출력폴더에 비교표.png와 사진N.jpg(원본 크기)를 만든다. 설정은 styles.py와 같다(main 등 사진 항목은 덮어씀)."""
import concurrent.futures as cf, json, pathlib, subprocess, sys, tempfile
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "photos"))
from caption import font
base, src, out, k = json.load(open(sys.argv[1], encoding="utf8")), sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4]
out.mkdir(parents=True, exist_ok=True); tmp = pathlib.Path(tempfile.mkdtemp())


def make(a):
    n, s = a; f, _, pos = s.partition("@"); m = [f, pos or "50% 40%", 1]; j = tmp / f"{n}.json"
    json.dump({**base, "main": m, "detail": m, "l": m, "r": m}, open(j, "w", encoding="utf8"), ensure_ascii=False)
    subprocess.run([sys.executable, str(H / "styles.py"), str(j), src, str(tmp / str(n)), k], check=True, capture_output=True)
    next((tmp / str(n)).glob("*.jpg")).replace(out / f"사진{n}.jpg")


P = sys.argv[5:]
with cf.ThreadPoolExecutor(3) as x: list(x.map(make, enumerate(P, 1)))
c = Image.new("RGB", (1580, -(-len(P) // 4) * 455 + 10), "white"); d = ImageDraw.Draw(c)
for i in range(len(P)):
    x, y = 10 + i % 4 * 393, 60 + i // 4 * 455
    c.paste(Image.open(out / f"사진{i + 1}.jpg").resize((380, 380), 3), (x, y)); d.text((x, y - 46), str(i + 1), font=font(34), fill="#111")
c.save(out / "비교표.png"); print(out / "비교표.png", len(P))
