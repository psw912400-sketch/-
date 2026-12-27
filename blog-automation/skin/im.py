"""psw2322(아이엠클리닝) 블로그 스킨: PC 배경, 위젯 코드 5개, 휴대폰 커버. 사용: python3 im.py 사진폴더 출력폴더

사진은 저장소에 없다. 지금 레이아웃(타이틀 높이 214, 위젯 5칸 y=310, 170x510)을 그대로 쓴다.
배경은 가운데 정렬이라 1920 화면의 x에 540을 더한 값이 이 그림의 x다.
"""
import pathlib, subprocess, sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
P, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
BLOG = "https://blog.naver.com/PostList.naver?blogId=psw2322&amp;from=postList&amp;categoryNo="
BLANK = "https://postfiles.pstatic.net/MjAyMjEyMDJfMTcy/MDAxNjY5OTQyMjI1OTA2.WXsSzd4CKer8EfPedNyxG2mMXJYVEWjnIPXAanWWESMg.0tFeKDBbMxy4uKIyeH1dXxSOqQjbsoCXYUY_kQqzkmEg.PNG.higore/0.png?type=w966"
QUOTE = "https://map.naver.com/p/entry/place/1310352893"  # 새 홈페이지가 열리면 홈페이지 주소#contact 로 바꾼다
W, H = 3000, 804
COLS = [540 + x for x in (485, 671, 857, 1043, 1229)]
CARD, BAR = (470, 168), (656, 88)  # y, 높이
ICON = {
    "ac": '<rect x="2.5" y="4" width="19" height="8.5" rx="2"/><path d="M6 9.3h12M7 16c0 1.6-1.5 1.6-1.5 3.6M12 16v4M17 16c0 1.6 1.5 1.6 1.5 3.6"/>',
    "wax": '<path d="M2.5 19.5 6.5 10h11l4 9.5zM12 10v9.5M4.6 14.6h14.8"/><path d="M17.5 2.5v4M15.5 4.5h4"/>',
    "carpet": '<rect x="3" y="6" width="18" height="12" rx="1.5"/><path d="M6.5 9.5h11v5h-11zM3 20.5v-2.4M7.5 20.5v-2.4M12 20.5v-2.4M16.5 20.5v-2.4M21 20.5v-2.4"/>',
    "building": '<path d="M4 21V5l8-2.5V21M12 9l8 2v10M2 21h20M7 8.5h2M7 12.5h2M7 16.5h2M15 14h2M15 17.5h2"/>',
    "shop": '<path d="M4 10.5V20h16v-9.5M3 8.5 5 4h14l2 4.5a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM9.5 20v-5.5h5V20"/>',
}
CARDS = [("에어컨 분해청소", "ac", 61), ("바닥왁스코팅", "wax", 49), ("카페트클리닝", "carpet", 50), ("관공서·학교", "building", 56), ("상가·식당", "shop", 52)]
FONT = '@font-face{font-family:J;src:url("https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_four@1.2/JalnanOTF00.woff")}*{box-sizing:border-box;margin:0}body{position:relative;overflow:hidden;font-family:J;letter-spacing:-.045em}div,img,svg{position:absolute}b,h1{font-weight:400}'


def panel(photo, x0, x1, slant, h, size, px, py, extra=""):
    """기울어진 사진 칸. x0, x1은 위쪽 변의 양 끝, 아래쪽은 slant만큼 왼쪽"""
    w = x1 - x0 + slant
    return (f'<div style="left:{x0 - slant}px;top:0;width:{w}px;height:{h}px;clip-path:polygon({slant}px 0,100% 0,{w - slant}px 100%,0 100%);'
            f'background:url({(P / photo).as_uri()}) {px}% {py}%/{size}px auto;{extra}"></div>')


def shot(doc, name, w, h):
    f, png = OUT / "_t.html", OUT / "_t.png"; f.write_text("<!doctype html><meta charset=utf-8><style>" + doc, encoding="utf8")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", f"--window-size={w},{h + 150}",
                    "--virtual-time-budget=6000", f"--screenshot={png}", f.as_uri()], check=True, capture_output=True, timeout=45)
    Image.open(png).convert("RGB").crop((0, 0, w, h)).save(OUT / name, quality=92, optimize=True, progressive=True, subsampling=0)
    f.unlink(); png.unlink()


cards = "".join(f'<div class=card style="left:{x}px"><svg viewBox="0 0 24 24">{ICON[i]}</svg><b>{t}</b></div>' for x, (t, i, _) in zip(COLS, CARDS))
marks = "".join(f'<img src="{(HERE / "marks").as_uri()}/{n}_white.png" style="position:static;height:{h}px">' for n, h in (("narajangter", 36), ("s2b", 28)))
HERO = 556
shot(f"""{FONT}body{{width:{W}px;height:{H}px;background:#EDF3FF}}
.hero{{left:0;top:0;width:{W}px;height:{HERO}px;background:#0B57E3;overflow:hidden}}
.top{{left:1570px;right:0;top:0;height:110px;-webkit-mask:linear-gradient(90deg,transparent,#000 160px);background:linear-gradient(rgba(5,30,90,.75),rgba(5,30,90,0))}}
.end{{left:2470px;right:0;top:0;height:100%;background:linear-gradient(90deg,rgba(11,87,227,0),#0B57E3 75%)}}
.tab{{left:1015px;top:0;width:333px;height:150px;background:#fff;border-radius:0 0 22px 22px}}.tab img{{left:24px;top:82px;width:285px}}
.txt{{left:1025px;top:170px;width:520px;color:#fff}}.txt>*{{position:static}}
.txt small{{display:block;font-size:21px;letter-spacing:-.02em;color:#CFE0FF}}.txt h1{{margin:8px 0 12px;font-size:51px;line-height:1.2}}
.txt p{{font-size:18.5px;line-height:1.55;letter-spacing:-.02em}}.marks{{display:flex;align-items:center;gap:26px;left:1025px;top:418px}}
.card{{top:{CARD[0]}px;width:170px;height:{CARD[1]}px;background:#fff;border-radius:18px;box-shadow:0 10px 26px rgba(6,40,120,.18)}}
.card svg{{left:55px;top:32px;width:60px;height:60px;fill:none;stroke:#0B57E3;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}}
.card b{{position:absolute;left:0;right:0;top:113px;text-align:center;font-size:21px;color:#0A2A66}}
.bar{{top:{BAR[0]}px;height:{BAR[1]}px;border-radius:18px;display:flex;align-items:center;justify-content:center;gap:16px;font-size:22px}}.bar *{{position:static}}
</style><div class=hero>{panel("im_W015.jpg", 1590, 1960, 110, HERO, 900, 74, 12, "filter:brightness(1.18);")}{panel("im_E007.jpg", 1972, 2250, 110, HERO, 860, 48, 20)}{panel("N111.jpg", 2262, 3110, 110, HERO, 1700, 100, 34)}
<div class=top></div><div class=end></div></div>
<div class=tab><img src="{(HERE.parent / "banners/imcleaning_logo.png").as_uri()}"></div>
<div class=txt><small>사무실 · 학교 · 관공서 종합청소</small><h1>분해하고, 씻고,<br>확인까지 합니다</h1><p>에어컨 분해세척, 바닥 왁스코팅, 카페트 클리닝<br>서울 송파에서 서울·경기·인천으로 출장합니다.</p></div>
<div class=marks>{marks}</div>{cards}
<div class=bar style="left:{COLS[0]}px;width:542px;background:#0B57E3;color:#fff"><span>전화 상담</span><b style="font-size:37px;letter-spacing:-.02em">010-7795-2322</b></div>
<div class=bar style="left:{COLS[3]}px;width:170px;background:#FEE500;color:#191600">카카오톡 상담</div>
<div class=bar style="left:{COLS[4]}px;width:170px;background:#0A2A66;color:#fff">견적 문의</div>""", "PC_배경.jpg", W, H)

low = [("tel:010-7795-2322", "전화 상담 010-7795-2322")] * 3 + [("https://pf.kakao.com/_eSnPG", "카카오톡 상담"), (QUOTE, "견적 문의")]
rect = lambda b: f"0,{b[0] - 310},170,{b[0] - 310 + b[1]}"
for n, ((t, _, c), (u, t2)) in enumerate(zip(CARDS, low), 1):
    (OUT / f"위젯{n}.txt").write_text(
        f'<img src="{BLANK}" width="170" height="510" usemap="#Map{n}" border="0">\n<map name="Map{n}" id="Map{n}">\n'
        f'  <area shape="rect" coords="{rect(CARD)}" href="{BLOG}{c}" target="_top" alt="{t}">\n'
        f'  <area shape="rect" coords="{rect(BAR)}" href="{u}"{"" if u.startswith("tel:") else " target=" + chr(34) + "_blank" + chr(34)} alt="{t2}">\n</map>\n', encoding="utf8")

FADE = "linear-gradient(0deg,#0B57E3 27%,rgba(11,87,227,.88) 39%,rgba(11,87,227,.35) 52%,rgba(11,87,227,0) 64%)"
for name, body in {
    "1_도심에어컨": f'<img src="{(P / "im_W015.jpg").as_uri()}" style="width:1330px;left:-90px;top:-40px;filter:brightness(1.32) contrast(1.05)">',
    "2_세가지작업": "".join(panel(f, a, b, 150, 860, s, x, y, "filter:brightness(1.25);") for f, a, b, s, x, y in
                         (("im_W015.jpg", 110, 560, 1250, 76, 10), ("im_E007.jpg", 572, 872, 1080, 44, 12), ("Y101.jpg", 884, 1400, 1500, 28, 42))),
    "3_두명작업": f'<img src="{(P / "Y101.jpg").as_uri()}" style="width:1560px;left:-90px;top:-150px;filter:brightness(1.3)">',
}.items():
    shot(f'{FONT}body{{width:1200px;height:1200px;background:#0B57E3}}</style>{body}<div style="inset:0;background:{FADE}"></div>', f"모바일_커버_{name}.jpg", 1200, 1200)
