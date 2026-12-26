#!/usr/bin/env python3
"""학교 행정실용 A4 한 장 안내문(올바른종합환경). 사용법: school.py 사진폴더 출력폴더
출력: 컬러 PDF(방문, 이메일)와 흑백 PDF(팩스). 고객사 실명과 확인되지 않은 조건은 쓰지 않는다."""
import pathlib, subprocess, sys
S, O = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:3]); F = "/tmp/thumb-fonts"; u = lambda f: (S / f).as_uri()
CSS = f"""@page{{size:A4;margin:0}}@font-face{{font-family:G;src:url(file://{F}/gmarket.woff)}}@font-face{{font-family:N;src:url(file://{F}/noto.ttf);font-weight:100 900}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:210mm;height:297mm;font:500 11.5pt/1.5 N;color:#16202e;word-break:keep-all;-webkit-print-color-adjust:exact;position:relative;overflow:hidden}}
h1,h2,h3,.g{{font-family:G;font-weight:400;letter-spacing:-.03em}}"""
CONTACT = "경기 광명시 일직로99번길 28, 1층 102호"
def color():
    card = lambda f, t, d: f'<div class="card"><img src="{u(f)}"><h3>{t}</h3><p>{d}</p></div>'
    ba = lambda a, b, t: f'<div class="ba"><div class="two"><div><img src="{u(a)}"><i>청소 전</i></div><div><img src="{u(b)}"><i class="y">청소 후</i></div></div><p>{t}</p></div>'
    return f"""<style>{CSS}
.top{{background:#00488C;color:#fff;padding:12mm 14mm 9mm}}.top img{{height:11mm;background:#fff;border-radius:2mm;padding:1.5mm 3mm}}.row{{display:flex;justify-content:space-between;align-items:center}}
.tag{{background:#FFDB00;color:#0B2545;font:400 13pt/1 G;padding:3mm 5mm 2.4mm;border-radius:2mm}}h1{{font-size:30pt;line-height:1.28;margin-top:7mm}}h1 b{{color:#FFDB00;font-weight:400}}.top p{{font-size:12.5pt;margin-top:3mm}}
.reg{{display:grid;grid-template-columns:repeat(4,1fr);background:#0B2545;color:#fff;text-align:center;font:400 11.5pt/1 G;padding:4.4mm 10mm 3.8mm}}.main{{padding:7mm 14mm 0}}h2{{color:#00488C;font-size:16pt;line-height:1;margin-bottom:3.5mm}}
.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm}}.card img{{width:100%;height:29mm;object-fit:cover;border-radius:2mm;display:block}}h3{{font-size:12.5pt;margin-top:2.4mm;line-height:1.3}}.card p{{font-size:9.8pt;line-height:1.45;color:#3a4656}}
.bas{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-bottom:6mm}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:1mm}}.two div{{position:relative}}.two img{{width:100%;height:36mm;object-fit:cover;display:block}}i{{position:absolute;left:1.5mm;top:1.5mm;background:#182232;color:#fff;font:400 9.5pt/1 G;padding:1.6mm 2.4mm 1.2mm;border-radius:1mm}}.y{{background:#FFDB00;color:#0B2545}}.ba p{{font-size:10pt;margin-top:1.5mm}}
.cards{{margin-bottom:6.5mm}}.info{{display:grid;grid-template-columns:1fr 1fr;gap:6mm}}.info div{{background:#EEF4FB;border-radius:3mm;padding:4.5mm 5mm}}.info h2{{font-size:14pt;margin-bottom:2.5mm}}li{{margin-left:5mm;font-size:10.6pt;line-height:1.6}}
.foot{{position:absolute;left:0;right:0;bottom:0;background:#00488C;color:#fff;padding:6.5mm 14mm 6mm;display:flex;justify-content:space-between;align-items:center}}.foot .g{{font-size:25pt;line-height:1.15;color:#FFDB00}}.foot p{{font-size:10pt;line-height:1.55}}</style>
<div class="top"><div class="row"><img src="{u('logo-horizontal.png')}"><span class="tag">여성기업</span></div><h1>학교 방학 청소와 냉난방기 세척<br><b>견적서를 보내드립니다</b></h1><p>교실부터 복도, 급식실까지 하도급 없이 직접 작업합니다.</p></div>
<div class="reg"><span>건물위생관리업 등록</span><span>소독업 등록</span><span>나라장터 등록</span><span>학교장터(S2B) 등록</span></div>
<div class="main"><h2>이런 작업을 합니다</h2><div class="cards">{card('s1.jpg','방학 대청소','교실, 복도, 계단, 창틀<br>칠판 위와 사물함 뒤')}{card('ac.jpg','냉난방기 세척','천장형과 1way<br>분해 후 고압 세척')}{card('hood-pressure-wash.jpg','급식실 후드','후드와 필터에 쌓인<br>기름때 세척')}{card('floor-wax-during.jpg','바닥 왁스','묵은 때를 씻어낸 뒤<br>왁스 코팅')}</div>
<h2>실제 중학교 작업 사진</h2><div class="bas">{ba('w1.jpg','w2.jpg','창틀에 쌓인 흙먼지 제거')}{ba('f1.jpg','f2.jpg','교실 바닥의 찌든 때 제거')}</div>
<div class="info"><div><h2>작업해 온 곳</h2><ul><li>용인, 광명 중학교 대청소</li><li>서울, 구리 초등학교 청소</li><li>인천 초·중·고 급식실 후드</li><li>서울 대학교 냉난방기 세척</li></ul></div><div><h2>견적에 필요한 내용</h2><ul><li>청소할 곳과 교실 수, 층수</li><li>냉난방기 종류와 대수</li><li>휴대폰으로 찍은 현장 사진</li><li>공사가 끝나는 날과 개학일</li></ul></div></div></div>
<div class="foot"><div><p>올바른종합환경 견적 문의</p><div class="g">010-4705-7970</div></div><p style="text-align:right">대표 박정분<br>psw2322@naver.com<br>{CONTACT}</p></div>"""
def fax():
    return f"""<style>{CSS}body{{padding:15mm 16mm;color:#000;font-size:14pt;line-height:1.55}}.b{{border:.7mm solid #000}}.hd{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:1mm solid #000;padding-bottom:4mm}}.hd .g{{font-size:24pt;line-height:1.1}}
h1{{font-size:29pt;line-height:1.3;margin:6mm 0 3mm}}.reg{{display:grid;grid-template-columns:1fr 1fr;margin:4mm 0 6mm;font-family:G;font-size:15pt}}.reg span{{border:.4mm solid #000;padding:3mm 4mm 2.2mm;margin:-.2mm}}h2{{font-size:18pt;margin-bottom:2.5mm}}li{{margin-left:7mm}}.s{{margin-bottom:5mm}}
.to{{padding:4mm 5mm;margin-top:5mm;font-size:14pt}}.ft{{position:absolute;left:16mm;right:16mm;bottom:14mm;padding:4mm;text-align:center}}.ft .g{{font-size:34pt;line-height:1.2}}</style>
<div class="hd"><div class="g">올바른종합환경</div><div>여성기업 · 대표 박정분</div></div><div class="to b">받는 곳: ____________________ 학교 행정실 &nbsp; 담당: ______________ 님</div>
<h1>학교 방학 청소, 냉난방기 세척<br>견적서를 보내드립니다</h1><p>교실부터 복도, 급식실까지 하도급 없이 직접 작업합니다.</p>
<div class="reg"><span>건물위생관리업 등록</span><span>소독업 등록</span><span>나라장터 등록</span><span>학교장터(S2B) 등록</span></div>
<div class="s"><h2>작업 분야</h2><ul><li>방학 대청소: 교실, 복도, 계단, 창틀, 칠판 위, 사물함 뒤</li><li>냉난방기 분해 세척, 바닥 세척과 왁스 코팅</li><li>급식실 후드와 필터 기름때 세척</li></ul></div>
<div class="s"><h2>작업해 온 곳</h2><ul><li>용인, 광명 중학교 대청소 / 서울, 구리 초등학교 청소</li><li>인천 초·중·고 급식실 후드 / 서울 대학교 냉난방기 세척</li></ul></div>
<div class="s"><h2>이것만 알려주세요</h2><ul><li>청소할 곳과 교실 수, 냉난방기 대수, 희망 날짜</li></ul></div>
<div class="ft b"><p>견적 문의</p><div class="g">010-4705-7970</div><p>psw2322@naver.com</p></div>"""
O.mkdir(parents=True, exist_ok=True); JS = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});for(const [h,o] of JSON.parse(process.argv[1])){await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);await p.pdf({path:o+'.pdf',preferCSSPageSize:true,printBackground:true});await p.screenshot({path:o+'.png'})}await b.close()})()"
import json; J = []
for n, f in (("올바른_학교안내문_컬러", color), ("올바른_학교안내문_팩스용", fax)):
    h = O / (n + ".html"); h.write_text('<!doctype html><meta charset="utf-8"><title>올바른종합환경 학교 청소 안내</title>' + f(), encoding="utf8"); J.append([str(h), str(O / n)])
subprocess.run(["node", "-e", JS, json.dumps(J)], check=True)
