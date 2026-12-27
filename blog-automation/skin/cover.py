"""휴대폰 커버(1200x1200) 생성. 사용: python3 cover.py 출력폴더 [아이엠 사진폴더]
사진폴더를 주면 아이엠클리닝 커버를 만든다(현장 사진은 저장소에 없음).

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

C = "11,85,168"
if len(sys.argv) > 2:  # 아이엠클리닝: 작업자가 오른쪽 가운데, 메뉴와 블로그 이름 사이에 오게 둔다
    ROOT, C = pathlib.Path(sys.argv[2]).resolve(), "11,87,227"
    DESIGNS = {"아이엠1": ("W044.jpg", 1800, -300, 0, 1.12), "아이엠2": ("N121.jpg", 1600, 10, -90, 1.3),
               "아이엠3": ("A14.jpg", 1500, 60, -40, 1.25)}

for name, (photo, w, x, y, bright) in DESIGNS.items():
    doc = f"""<!doctype html><meta charset=utf-8><style>*{{margin:0}}
body{{width:1200px;height:1200px;position:relative;overflow:hidden;background:rgb({C})}}
img{{position:absolute;width:{w}px;left:{x}px;top:{y}px;filter:brightness({bright}) contrast(1.08) saturate(1.12)}}
.g{{position:absolute;inset:0;background:linear-gradient(90deg,rgb({C}) {x / 12 + .5}%,rgba({C},.72) {x / 12 + 14}%,rgba({C},0) {x / 12 + 40}%),linear-gradient(0deg,rgb({C}) 30%,rgba({C},.9) 42%,rgba({C},.45) 54%,rgba({C},0) 68%)}}</style>
<img src="{(ROOT / photo).as_uri()}"><div class=g></div>"""
    f, png = OUT / "_c.html", OUT / "_c.png"
    f.write_text(doc, encoding="utf8")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1200,1350",
                    "--virtual-time-budget=5000", f"--screenshot={png}", f.as_uri()], check=True, capture_output=True, timeout=30)
    Image.open(png).convert("RGB").crop((0, 0, 1200, 1200)).save(OUT / f"모바일_커버_{name}.jpg", quality=93, optimize=True, progressive=True, subsampling=0)
    f.unlink(); png.unlink()
