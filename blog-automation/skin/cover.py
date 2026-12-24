"""휴대폰 커버(1200x1200) 생성. 사용: python3 cover.py 출력폴더

네이버는 커버를 검정 40%로 덮고, 화면 폭에 따라 좌우를 잘라 가운데 900~1090px만 보여준다.
위 130px에는 메뉴, 약 480px 아래에는 블로그 이름과 버튼이 겹치므로 작업자는 그 사이에 오게 둔다.
"""
import pathlib, subprocess, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1]).resolve()
# 커버 속 글씨는 검정 40%에 회색으로 탁해지므로 넣지 않는다. 원본 1800px 사진만 사용
# 이름: (사진, 확대 폭 px, 왼쪽, 위, 밝기)
DESIGNS = {"에어컨": ("images/ac-covering.jpg", 1560, 130, -150, 1.6),
           "바닥왁스": ("images/office-floor.jpg", 1560, 60, -330, 1.35)}

for name, (photo, w, x, y, bright) in DESIGNS.items():
    doc = f"""<!doctype html><meta charset=utf-8><style>*{{margin:0}}
body{{width:1200px;height:1200px;position:relative;overflow:hidden;background:#0B55A8}}
img{{position:absolute;width:{w}px;left:{x}px;top:{y}px;filter:brightness({bright}) contrast(1.08) saturate(1.12)}}
.g{{position:absolute;inset:0;background:linear-gradient(90deg,#0B55A8 {x / 12 + .5}%,rgba(11,85,168,.72) {x / 12 + 14}%,rgba(11,85,168,0) {x / 12 + 40}%),linear-gradient(0deg,#0B55A8 30%,rgba(11,85,168,.9) 42%,rgba(11,85,168,.45) 54%,rgba(11,85,168,0) 68%)}}</style>
<img src="{(ROOT / photo).as_uri()}"><div class=g></div>"""
    f, png = OUT / "_c.html", OUT / "_c.png"
    f.write_text(doc, encoding="utf8")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1200,1350",
                    "--virtual-time-budget=5000", f"--screenshot={png}", f.as_uri()], check=True, capture_output=True, timeout=30)
    Image.open(png).convert("RGB").crop((0, 0, 1200, 1200)).save(OUT / f"모바일_커버_{name}.jpg", quality=93, optimize=True, progressive=True, subsampling=0)
    f.unlink(); png.unlink()
