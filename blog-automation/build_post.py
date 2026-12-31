#!/usr/bin/env python3
"""원고(txt)와 사진으로 업로드 패키지 폴더를 만든다. 다음에 make_handoff.py로 묶는다.
사용법: build_post.py 설정.json 원고.txt 사진폴더 썸네일.jpg 출력상위폴더
설정: brand(ab|im), post_id, version, post_type(case|info), title, alt[], tags, news(새소식 txt 경로, 선택)
원고 문법: [사진키|사진 안 설명|tl|tr|bl], ■ 소제목, **굵게**, ==노랑==, ==파|파랑==, ==초|초록==
사진키가 I9(효과 이미지)이거나 B9(전후 비교)이면 설명과 로고를 덧씌우지 않는다. 배너는 자동으로 맨 끝에 붙는다."""
import csv, html, json, os, pathlib, re, shutil, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "photos"))
from PIL import Image, ImageOps
from caption import caption
from optimize import encode
cfg, src, pics, thumb, out = json.load(open(sys.argv[1], encoding="utf8")), open(sys.argv[2], encoding="utf8").read(), *map(pathlib.Path, sys.argv[3:6])
ab = cfg["brand"] == "ab"
name, blog, tel, ban = ("올바른종합환경", "pink123bird", "010-4705-7970", "olbareun_call.png") if ab else ("아이엠클리닝", "psw2322", "010-7795-2322", "imcleaning_call.png")
P = out / f"{cfg['post_id']}_v{cfg['version']}"
if P.exists(): shutil.rmtree(P)
(P / "images").mkdir(parents=True)
def save(im, f, kb=330, w=1200):
    im = ImageOps.exif_transpose(im).convert("RGB")
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    n = Image.new("RGB", im.size); n.paste(im); (P / "images" / f).write_bytes(encode(n, kb, 90)[0])
save(Image.open(thumb), "00_thumbnail.jpg", 420)
COL = {"": ("fff8b2", "굵게 + 연한 노란 배경"), "파": ("d6eaff", "굵게 + 연한 파란 배경"), "초": ("d9f5d6", "굵게 + 연한 초록 배경")}
mark = {k: [] for k in ("굵은 소제목", "굵게", *[v[1] for v in COL.values()])}
rows, H_, T_ = [], [], []; n = 0; prev = None
def gap(k): H_.append("<p><br></p>" * k); T_.extend([""] * k)
def rich(b):
    def hl(m):
        c, t = m[1] or "", m[2]; mark[COL[c][1]].append(" ".join(t.split())); return f'<b><span style="background-color:#{COL[c][0]};color:#000">{t}</span></b>'
    def bo(m): mark["굵게"].append(" ".join(m[1].split())); return f"<b>{m[1]}</b>"
    b = re.sub(r"==(?:(파|초)\|)?(.+?)==", hl, html.escape(b, quote=False), flags=re.S); b = re.sub(r"\*\*(.+?)\*\*", bo, b, flags=re.S)
    return b.replace(f"☎ {tel}", f'<a href="tel:{tel}"><b>☎ {tel}</b></a>').replace("\n", "<br>")
plain = lambda b: re.sub(r"==(?:(?:파|초)\|)?|\*\*", "", b)
for b in [x.strip() for x in re.split(r"\n\s*\n", src.strip())]:
    m = re.fullmatch(r"\[([A-Z]\d+)\|([^|]*)\|(tl|tr|bl)\]", b)
    kind = "pic" if m else "head" if b.startswith("■") else "text"
    if prev: gap({("pic", "text"): 0, ("pic", "pic"): 1, ("head", "pic"): 1, ("head", "text"): 1, ("text", "text"): 1}.get((prev, kind), 3))
    if m:
        n += 1; f = f"{n:02d}.jpg"; im = ImageOps.exif_transpose(Image.open(pics / f"{m[1]}.jpg"))
        save(im if m[1][1] == "9" else caption(im, m[2], m[3], cfg["brand"]), f); rows.append((f, m[1], m[2]))
        H_.append(f"<p>[사진 {n:02d}]</p>"); T_.append(f"[사진 {n:02d}]")
    elif kind == "head":
        t = b[1:].strip(); mark["굵은 소제목"].append(t); H_.append(f'<p><b style="font-size:19px">{html.escape(t)}</b></p>'); T_.append(t)
    else: H_.append(f"<p>{rich(b)}</p>"); T_.append(plain(b))
    prev = kind
n += 1; bf = f"{n:02d}_문의배너.jpg"; Image.open(H / "banners" / ban).convert("RGB").save(P / "images" / bf, quality=92); rows.append((bf, "배너", ""))
gap(3); H_.append(f"<p>[사진 {n:02d}]</p>"); T_.append(f"[사진 {n:02d}]"); gap(1); H_.append(f"<p>{cfg['tags']}</p>"); T_.append(cfg["tags"])
W = lambda f, s, e="utf8": (P / f).write_text(s, encoding=e)
head = f'<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{html.escape(cfg["title"])}</title><style>body{{max-width:560px;margin:0 auto;padding:20px 16px;font:16px/1.8 "Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:#000;background:#fff;text-align:center;word-break:keep-all}}p{{margin:0}}img{{width:100%;display:block}}</style><body>'
body = "\n".join(H_)
W("붙여넣기용.html", head + body + "</body></html>"); W("붙여넣기용.txt", cfg["title"] + "\n\n" + "\n".join(T_) + "\n", "utf-8-sig")
F = {r[0][:2]: r[0] for r in rows}
W("미리보기.html", head + '<img src="images/00_thumbnail.jpg">' + re.sub(r"\[사진 (\d\d)\]", lambda m: f'<img src="images/{F[m[1]]}">', body) + "</body></html>")
W("편집지시서.md", "# 편집지시서\n\n" + "\n".join(f"## {k}\n" + "".join(f"- {x}\n" for x in v) for k, v in mark.items()))
with open(P / "photo_map.csv", "w", encoding="utf-8-sig", newline="") as f: csv.writer(f).writerows([("파일명", "원본(제공받은 사진 번호)", "사진 안 설명"), *rows])
if cfg.get("news"): shutil.copy(cfg["news"], P / "플레이스_새소식.txt")
W("manifest.json", json.dumps({"post_id": cfg["post_id"], "version": cfg["version"], "brand": name, "blog_id": blog, "post_type": cfg.get("post_type", "case"), "title": cfg["title"], "title_candidates": cfg.get("alt", []), "approval_status": "pending", "publish_status": "not_started", "banner_link": "tel:" + tel}, ensure_ascii=False, indent=2))
print(P, "본문", len(re.sub(r"\s", "", plain(re.sub(r"\[[A-Z]\d.*?\]", "", src)))), "이미지", n + 1)
