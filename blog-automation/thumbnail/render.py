"""블로그 썸네일(1080x1080 정사각형 JPG) 생성.

표지:      python3 render.py cover --brand ab 사진.jpg -o 출력.jpg --title "첫 줄|*강조 줄|셋째 줄" --sub "부제" --foot "전화번호"
전후 비교: python3 render.py ba --brand im 전.jpg 후.jpg -o 출력.jpg --tag "바닥 왁스" --title "제목" --sub "부제"

굵은 글자:  python3 render.py bold --brand ab 사진.jpg -o 출력.jpg --title "첫 줄|*강조 줄"
사진 2장:   python3 render.py duo --brand im 1.jpg 2.jpg -o 출력.jpg --title "한 줄 제목"

--brand: ab(올바른종합환경, 파랑·노랑) / im(아이엠클리닝, 흰·파·검) / im-dark(아이엠클리닝, 검정 바탕)
제목은 | 로 줄을 나누고, 강조할 줄 앞에 * 를 붙입니다. 부제도 | 로 줄을 나눌 수 있습니다. --pos 로 사진 위치를 조절합니다.
전후 비교에는 같은 현장, 같은 부위의 사진만 사용하세요.
"""
import argparse, html, pathlib, subprocess, tempfile, urllib.request
from PIL import Image

CHROME = "/opt/pw-browsers/chromium"
FONT = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/woff2/Pretendard-%s.woff2"
# 제목·업체명 글꼴. 기본은 두 업체 모두 잘난체, 아이엠클리닝 사진 2장 틀(duo)만 도현체
ROUND = {
    "jalnan": "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_four@1.2/JalnanOTF00.woff",
    "dohyeon": "https://raw.githubusercontent.com/google/fonts/main/ofl/dohyeon/DoHyeon-Regular.ttf",
    "jua": "https://raw.githubusercontent.com/google/fonts/main/ofl/jua/Jua-Regular.ttf",
    "nanum": "https://cdn.jsdelivr.net/gh/innks/NanumSquareRound@master/NanumSquareRoundEB.woff2",
}

# rgb: 바탕색, fg: 글자, hi: 강조 줄, tag/tagfg: 태그
BRANDS = {
    "ab": dict(rgb="0,72,140", fg="#fff", hi="#FFDB00", tag="#FFDB00", tagfg="#003E78", name="올바른종합환경"),
    "ab-yellow": dict(rgb="255,219,0", fg="#0B2545", hi="#0057C8", tag="#0058A3", tagfg="#FFDB00", name="올바른종합환경"),
    "ab-white": dict(rgb="255,255,255", fg="#0B2545", hi="#0068C9", tag="#0058A3", tagfg="#fff", name="올바른종합환경"),
    "ab-white-yellow": dict(rgb="255,255,255", fg="#0058A3", hi="#0058A3", tag="#FFDB00", tagfg="#003E78", name="올바른종합환경", mark="#FFDB00"),
    "ab-sky": dict(rgb="0,72,140", fg="#fff", hi="#8FD3FF", tag="#fff", tagfg="#00488C", name="올바른종합환경"),
    "im": dict(rgb="255,255,255", fg="#111", hi="#0B5CFF", tag="#0B5CFF", tagfg="#fff", name="아이엠클리닝"),
    "im-dark": dict(rgb="10,12,18", fg="#fff", hi="#4C9BFF", tag="#0B5CFF", tagfg="#fff", name="아이엠클리닝"),
}

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("kind", choices=["cover", "ba", "bold", "duo"])
p.add_argument("photos", nargs="+")
p.add_argument("-o", "--out", required=True)
p.add_argument("--brand", choices=BRANDS, required=True)
p.add_argument("--tag", default="")
p.add_argument("--title", required=True)
p.add_argument("--sub", default="")
p.add_argument("--foot", default="", help="오른쪽 아래 문구(전화번호 등)")
p.add_argument("--pos", default="50% 50%")
p.add_argument("--font", choices=ROUND, help="글꼴 (기본: jalnan, im의 duo만 dohyeon)")
p.add_argument("--scale", type=float, default=1.0, help="표지 글씨 크기 배율. 0.8이면 글씨가 작아지고 사진이 더 넓게 보임")
p.add_argument("--thin", type=float, default=0, help="잘난체 제목 획을 깎는 정도(px). 0이면 원래 굵기, 얇게는 1.8")
p.add_argument("--pos2", default="50% 50%", help="duo의 두 번째 사진 위치")
p.add_argument("--zoom", type=float, default=1.0, help="표지 사진 확대")
p.add_argument("--up", type=int, default=0, help="표지 사진을 위로 올릴 픽셀")
a = p.parse_args()
if len(a.photos) != (2 if a.kind in ("ba", "duo") else 1):
    p.error("cover·bold는 사진 1장, ba·duo는 사진 2장이 필요합니다.")
b = BRANDS[a.brand]
a.font = a.font or ("dohyeon" if a.kind == "duo" and not a.brand.startswith("ab") else "jalnan")
# 원본처럼 잘난체는 자간을 좁히고, 도현체는 획을 살짝 굵게
drop = round((1 - a.scale) * 62)  # 글씨를 줄인 만큼 바탕색을 아래로 내려 사진을 넓게
tight = {"jalnan": "-.065em", "dohyeon": "-.01em"}.get(a.font, "-.02em")
thick = ".022em" if a.font == "dohyeon" else "0"
tsize = {"jalnan": 100, "dohyeon": 118}.get(a.font, 106)

cache = pathlib.Path(tempfile.gettempdir()) / "thumb-fonts"
cache.mkdir(exist_ok=True)
faces = ""
for name, weight in (("SemiBold", 600), ("ExtraBold", 800)):
    f = cache / f"{name}.woff2"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(FONT % name).read())
    faces += f"@font-face{{font-family:P;font-weight:{weight};src:url({f.as_uri()})}}"

f = cache / (a.font + pathlib.Path(ROUND[a.font]).suffix)
if not f.exists():
    f.write_bytes(urllib.request.urlopen(ROUND[a.font]).read())
rounded = f"@font-face{{font-family:R;src:url({f.as_uri()})}}"
faces += rounded

lines = "".join(
    f"<span{' class=hi' if l.startswith('*') else ''}>{html.escape(l.lstrip('*')) if a.kind == 'bold' else '<u>' + html.escape(l.lstrip('*')) + '</u>'}</span>" for l in a.title.split("|")
)
src = [pathlib.Path(x).resolve().as_uri() for x in a.photos]
# 태그를 비우면 업체명을 태그에 넣고, 아래 업체명은 생략
tag = f"<div class=tag><b>{html.escape(a.tag or b['name'])}</b></div>"
text = f"{tag}<h1>{lines}</h1><i></i><p>{html.escape(a.sub).replace('|', '<br>')}</p>"
if a.kind == "cover":
    main = f'<img class=bg src="{src[0]}"><div class=fade></div><div class=txt>{text}</div>'
elif a.kind == "ba":
    main = f"""<div class=pair><div><img src="{src[0]}"><em>BEFORE</em></div>
<div><img src="{src[1]}"><em class=on>AFTER</em></div></div><div class=txt>{text}</div>"""
else:
    main = ""
# 잘난체는 굵기가 하나뿐이라 SVG 필터로 획을 깎아 얇게 표현
thin = a.thin if a.font == "jalnan" else 0
svg = f"""<svg width=0 height=0 style="position:absolute"><filter id=t1><feMorphology operator=erode radius={thin} /></filter>
<filter id=t2><feMorphology operator=erode radius={thin * .4:.2f} /></filter></svg>""" if thin else ""
thin_css = "h1 u{filter:url(#t1)}.tag b,p,.foot span{filter:url(#t2)}" if thin else ""
mark = f"h1 .hi{{width:fit-content;padding:0 14px 0 0;background:linear-gradient(transparent 62%,{b['mark']} 62%,{b['mark']} 94%,transparent 94%)}}" if b.get("mark") else ""
foot_name = b["name"] if a.tag else ""

doc = f"""<!doctype html><meta charset=utf-8><style>{faces}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1080px;position:relative;overflow:hidden;font-family:R,P;font-weight:400;word-break:keep-all;letter-spacing:-.02em;color:{b['fg']};background:rgb({b['rgb']})}}
.bg{{position:absolute;top:{-a.up}px;left:calc((1080px - {1080 * a.zoom}px) * {float(a.pos.split('%')[0]) / 100});width:{1080 * a.zoom}px;height:{810 * a.zoom}px;object-fit:cover}}
.fade{{position:absolute;inset:0;background:linear-gradient(to bottom,rgba({b['rgb']},.04) 0%,rgba({b['rgb']},.04) {32 + drop}%,rgba({b['rgb']},.88) {52 + drop}%,rgb({b['rgb']}) {64 + drop}%)}}
.txt{{position:absolute;left:60px;right:60px;bottom:112px}}
.tag{{display:inline-block;background:{b['tag']};color:{b['tagfg']};font-size:{42 * a.scale:.0f}px;padding:{14 * a.scale:.0f}px {24 * a.scale:.0f}px {8 * a.scale:.0f}px;border-radius:10px;margin-bottom:20px}}
h1{{font-size:{tsize * a.scale if a.kind == 'cover' else 84}px;font-weight:400;line-height:1.14;letter-spacing:{tight};-webkit-text-stroke:{thick} currentColor}}
h1 span{{display:block;white-space:nowrap}}.hi{{color:{b['hi']}}}
i{{display:block;width:84px;height:9px;background:{b['hi']};margin:20px 0 14px}}
p{{font-size:{41 * max(a.scale, .86):.0f}px;line-height:1.36}}
.foot{{position:absolute;left:60px;right:60px;bottom:36px;padding-top:20px;display:flex;justify-content:space-between;font-size:35px}}
.pair{{position:absolute;left:36px;right:36px;top:36px;display:flex;gap:18px}}
.pair div{{position:relative;flex:1;height:525px;border-radius:24px;overflow:hidden}}
.pair img{{width:100%;height:100%;object-fit:cover;object-position:{a.pos}}}
em{{position:absolute;left:20px;top:20px;font:800 32px P;letter-spacing:0;color:#fff;background:#111;padding:8px 22px;border-radius:40px}}
em.on{{background:{b['tag']};color:{b['tagfg']}}}
u{{display:inline-block;text-decoration:none}}.tag b{{display:inline-block;font-weight:400}}{thin_css}{mark}</style>{svg}{main}<div class=foot><span>{foot_name}</span><span>{html.escape(a.foot)}</span></div>"""

if a.kind == "bold":
    name, hi = {"ab": ("#1F49C4", "#FFDB00")}.get(a.brand[:2], ("#0B5CFF", "#7DB8FF"))
    longest = max(sum(.9 if ord(c) > 255 else .3 for c in l.lstrip("*")) for l in a.title.split("|"))
    size = min(150, int(940 / longest))  # 가장 긴 줄이 좌우 여백 안에 들어오도록
    doc = f"""<!doctype html><meta charset=utf-8><style>{rounded}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1080px;position:relative;overflow:hidden;font-family:R;letter-spacing:{tight};text-align:center}}
img{{position:absolute;inset:0;width:1080px;height:1080px;object-fit:cover;object-position:{a.pos}}}
.dim{{position:absolute;inset:0;background:rgba(0,0,0,.42)}}
.c{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:14px}}
.c *{{display:block;white-space:nowrap;paint-order:stroke fill;-webkit-text-stroke:20px #111;color:#fff;font-size:{size}px;line-height:1.12}}
.c .hi{{color:{hi}}}.c b{{font-weight:400;font-size:112px;color:{name};-webkit-text-stroke-color:#fff}}</style>
<img src="{src[0]}"><div class=dim></div><div class=c><b>{b['name']}</b>{lines}</div>"""

if a.kind == "duo":
    head = "서울·경기·인천 청소, <b>올바른</b>종합환경" if a.brand.startswith("ab") else "종합청소대행사, <b>아이엠</b>클리닝"
    blue = "#0058A3" if a.brand.startswith("ab") else "#1F4FB5"
    size = min(104, int(960 / max(1, sum(.92 if ord(c) > 255 else .4 for c in a.title))))
    doc = f"""<!doctype html><meta charset=utf-8><style>{rounded}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1080px;position:relative;background:#fff;color:#0b0b0b;font-family:R;overflow:hidden}}
div{{position:absolute;left:50px;right:50px;white-space:nowrap;letter-spacing:{tight};-webkit-text-stroke:{thick} currentColor}}b{{font-weight:400;color:{blue}}}
.h{{top:22px;font-size:62px}}.r{{top:106px;height:10px;border:solid #111;border-width:3px 0}}
.p{{top:140px;height:750px;display:flex;border:2px solid #111;gap:2px;background:#111}}.p img{{width:50%;flex:1;min-width:0;height:100%;object-fit:cover}}
.l{{top:914px;height:3px;background:#111}}.t{{top:917px;height:163px;display:flex;align-items:center;font-size:{size}px}}</style>
<div class=h>{head}</div><div class=r></div><div class=p><img src="{src[0]}" style="object-position:{a.pos}"><img src="{src[1]}" style="object-position:{a.pos2}"></div>
<div class=l></div><div class=t>{html.escape(a.title)}</div>"""

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / "t.html").write_text(doc, encoding="utf8")
    subprocess.run(
        [CHROME, "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files",
         "--window-size=1080,1200", "--force-device-scale-factor=3", "--virtual-time-budget=4000", f"--screenshot={d / 't.png'}", (d / "t.html").as_uri()],
        check=True, capture_output=True)
    Image.open(d / "t.png").convert("RGB").crop((0, 0, 3240, 3240)).resize((1080, 1080), Image.LANCZOS).save(a.out, quality=86, optimize=True, progressive=True)
