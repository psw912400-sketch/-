#!/usr/bin/env python3
"""발행한 네이버 글의 사진이 '사진' 버튼으로 정상 등록됐는지 확인한다.  사용법: check_post_images.py 블로그ID 글번호
주소로 붙여넣은 사진은 fileSize가 0이고 주소에 ?type=w1이 남는다. 이런 글은 통합검색에서 썸네일 1장만 나왔다(2026-12-25 비교)."""
import html, json, re, sys, urllib.request
b, l = sys.argv[1:3]
s = urllib.request.urlopen(urllib.request.Request(f"https://blog.naver.com/PostView.naver?blogId={b}&logNo={l}", headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf8", "ignore")
im = [j for m in re.findall(r"data-linkdata='([^']*)'", s[s.find("se-main-container"):]) if "src" in (j := json.loads(html.unescape(m)))]
bad = [i for i, j in enumerate(im) if str(j.get("fileSize", "0")) == "0" or "type=w1" in j["src"]]
print(f"사진 {len(im)}장, 정상 등록 {len(im) - len(bad)}장, 다시 올려야 할 사진 {len(bad)}장")
sys.exit(1 if bad or not im else 0)
