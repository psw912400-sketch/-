"""pink123bird 블로그 스킨 생성: PC 배경, 위젯 코드 5개, 모바일 커버. 사용: python3 build.py 출력폴더

좌표는 현재 레이아웃 실측값(1920 화면): 위젯 5칸 x=485,671,857,1043,1229, 폭 170, y=677~960.
배경은 가운데 정렬되므로 가운데(1500)를 기준으로 배치한다.
"""
import pathlib, subprocess, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
IMG = (ROOT / "images").as_uri()
BLOG = "https://blog.naver.com/PostList.naver?blogId=pink123bird&amp;from=postList&amp;categoryNo="
HOME = "https://www.xn--289ak5vi3bkzp61czz1a2pb.com/"
BLANK = "https://postfiles.pstatic.net/MjAxOTA1MjBfMTEz/MDAxNTU4MzA4NDc4NTg0.wx1K44NggC0_d8-8fLWDeQ5ZOF7FrgZBHi1_7bBT9hAg.h6ZJ3EObz8Drp1-dQkpH7MEcdebAzAKpA0yKewCbhLwg.PNG.pink123bird/%EB%A0%88%EC%9D%B4%EC%96%B4.png?type=w966"
W, H, TOP = 3000, 965, 677
COLS = [1500 - 960 + x for x in (485, 671, 857, 1043, 1229)]
ICON = {  # 24x24 선 아이콘
    "ac": '<rect x="2.5" y="4" width="19" height="8.5" rx="2"/><path d="M6 9.3h12M7 16c0 1.6-1.5 1.6-1.5 3.6M12 16v4M17 16c0 1.6 1.5 1.6 1.5 3.6"/>',
    "wax": '<path d="M2.5 19.5 6.5 10h11l4 9.5zM12 10v9.5M4.6 14.6h14.8"/><path d="M17.5 2.5v4M15.5 4.5h4"/>',
    "carpet": '<rect x="3" y="6" width="18" height="12" rx="1.5"/><path d="M6.5 9.5h11v5h-11zM3 20.5v-2.4M7.5 20.5v-2.4M12 20.5v-2.4M16.5 20.5v-2.4M21 20.5v-2.4"/>',
    "building": '<path d="M4 21V5l8-2.5V21M12 9l8 2v10M2 21h20M7 8.5h2M7 12.5h2M7 16.5h2M15 14h2M15 17.5h2"/>',
    "cases": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="m3.5 16.5 5-5 4 4 3-3 5 5"/><circle cx="16" cy="9" r="1.6"/>',
}
CARDS = [("에어컨 청소", "ac", BLOG + "28"), ("바닥 왁스", "wax", BLOG + "21"), ("카페트 청소", "carpet", BLOG + "22"),
         ("학교·관공서", "building", BLOG + "19"), ("시공사례", "cases", HOME + "works/")]

cards = "".join(
    f'<div class=card style="left:{x}px"><svg viewBox="0 0 24 24">{ICON[i]}</svg><b>{t}</b></div>'
    for x, (t, i, _) in zip(COLS, CARDS))
FONT = '@import url("https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css");*{box-sizing:border-box;margin:0}'
page = f"""<!doctype html><meta charset=utf-8><style>{FONT}
body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#fff;font-family:Pretendard;letter-spacing:-.03em;color:#0B2545}}
div,img,svg{{position:absolute}}
.logo{{left:1400px;top:8px;width:200px}}
.hero{{left:0;top:76px;width:{W}px;height:544px;background:#073B73;overflow:hidden}}
.hero img{{left:1330px;top:-215px;width:1670px}}
.shade{{inset:0;background:linear-gradient(90deg,#073B73 0 1330px,rgba(7,59,115,.86) 1520px,rgba(7,59,115,.2) 1880px,rgba(7,59,115,.05) 2200px)}}
.txt{{left:1025px;top:92px;width:760px;color:#fff}}
.txt>*{{position:static}}
.txt small{{display:block;font-size:22px;font-weight:600;color:#FFDB00;letter-spacing:-.01em}}
.txt h1{{margin:14px 0 18px;font-size:62px;font-weight:800;line-height:1.24}}
.txt p{{font-size:22px;line-height:1.6;opacity:.94}}
.tags{{display:flex;gap:10px;margin-top:30px}}.tags span{{border:1.5px solid rgba(255,255,255,.55);border-radius:99px;padding:9px 18px;font-size:18px;font-weight:600}}
.low{{left:0;top:620px;width:{W}px;height:{H - 620}px;background:#F2F6FB}}
.card{{top:{TOP - 22}px;width:170px;height:176px;background:#fff;border-radius:18px;box-shadow:0 8px 24px rgba(7,59,115,.12);text-align:center}}
.card svg{{left:57px;top:34px;width:56px;height:56px;fill:none;stroke:#0058A3;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}}
.card b{{position:absolute;left:0;right:0;top:112px;font-size:22px;font-weight:700}}
.bar{{top:851px;height:86px;border-radius:18px;display:flex;align-items:center;justify-content:center;gap:16px;font-weight:700;font-size:22px}}
.tel{{left:{COLS[0]}px;width:{COLS[2] + 170 - COLS[0]}px;background:#073B73;color:#fff}}.tel span{{font-size:21px;font-weight:600}}.tel b{{font-size:36px;font-weight:800;color:#FFDB00;letter-spacing:0}}
.kakao{{left:{COLS[3]}px;width:170px;background:#FEE500;color:#191600}}.quote{{left:{COLS[4]}px;width:170px;background:#0068C9;color:#fff}}
</style>
<img class=logo src="{IMG}/logo-horizontal.png">
<div class=hero><img src="{IMG}/ac-covering.jpg"><div class=shade></div><div class=txt><small>사무실 · 학교 · 관공서 청소 전문</small>
<h1>보이지 않는 곳까지<br>올바르게 청소합니다</h1><p>에어컨 분해세척부터 바닥 왁스, 카페트 청소까지<br>서울·경기·인천 현장에서 직접 작업합니다.</p>
<div class=tags><span>건물위생관리업 등록</span><span>여성기업</span><span>나라장터</span><span>학교장터 S2B</span></div></div></div>
<div class=low></div>{cards}
<div class="bar tel"><span>전화 상담</span><b>010-4705-7970</b></div><div class="bar kakao">카카오톡 상담</div><div class="bar quote">견적 문의</div>"""
cover = f"""<!doctype html><meta charset=utf-8><style>*{{margin:0}}body{{width:1200px;height:1200px;position:relative;overflow:hidden}}
img{{position:absolute;height:1200px;left:-175px}}div{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,59,115,.12),rgba(7,59,115,.2) 45%,rgba(5,40,80,.88))}}</style>
<img src="{IMG}/ac-covering.jpg"><div></div>"""


def shot(doc, name, w, h):
    f = OUT / "_t.html"; f.write_text(doc, encoding="utf8"); png = OUT / "_t.png"
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--window-size={w},{h + 150}", "--virtual-time-budget=6000", f"--screenshot={png}", f.as_uri()], check=True, capture_output=True, timeout=45)
    Image.open(png).convert("RGB").crop((0, 0, w, h)).save(OUT / name, quality=92, optimize=True, progressive=True, subsampling=0)
    f.unlink(); png.unlink()


shot(page, "PC_배경.jpg", W, H)
shot(cover, "모바일_커버.jpg", 1200, 1200)
low = [HOME + "#contact"] * 3 + ["https://pf.kakao.com/_xoYxjIT", HOME + "#contact"]
for n, ((t, _, url), url2) in enumerate(zip(CARDS, low), 1):
    a = f'  <area shape="rect" coords="0,0,170,154" href="{url}" target="_blank" alt="{t}">\n'
    a += f'  <area shape="rect" coords="0,174,170,260" href="{url2}" target="_blank" alt="상담">\n'
    (OUT / f"위젯{n}.txt").write_text(f'<img src="{BLANK}" width="170" height="283" usemap="#Map{n}" border="0">\n<map name="Map{n}" id="Map{n}">\n{a}</map>\n', encoding="utf8")
