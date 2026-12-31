#!/usr/bin/env python3
"""네이버 공식 검색 API(블로그)로 두 블로그 글의 순서를 확인하고 지난 기록과 비교한다.
사용법: NAVER_CLIENT_ID=… rank_api.py [기록.json] [키워드 …]   (키워드가 없으면 keywords.txt 전체)
- Client Secret은 코드나 저장소에 적지 않는다. 환경의 보안 저장소가 요청에 넣어준다.
- 정확도순 100개 안의 순서이며, 통합검색 화면의 실제 위치와는 다를 수 있다."""
import datetime, html, json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
API = os.environ.get("NAVER_API", "https://openapi.naver.com/v1/search/blog.json")
OUR = {"pink123bird": "올바른", "psw2322": "아이엠"}

def search(q):
    u = API + "?" + urllib.parse.urlencode({"query": q, "display": 100, "start": 1, "sort": "sim"})
    h = {"X-Naver-Client-Id": os.environ.get("NAVER_CLIENT_ID", ""),
         "X-Naver-Client-Secret": os.environ.get("NAVER_CLIENT_SECRET", "placeholder")}
    for t in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=15))["items"]
        except urllib.error.HTTPError as e:
            if e.code == 429 and t < 2: time.sleep(2); continue
            sys.exit(f"조회 실패 {e.code}: {e.read().decode('utf8', 'ignore')[:200]}")

def ours(items):
    o = []
    for i, x in enumerate(items, 1):
        m = re.search(r"blog\.naver\.com/([\w-]+)(?:/|\?.*?logNo=)(\d{9,})", x["link"])
        if m and m[1] in OUR:
            o.append([i, m[1], m[2], html.unescape(re.sub("<[^>]+>", "", x["title"]))])
    return o

def main(a):
    f = pathlib.Path(a.pop(0)) if a and a[0].endswith(".json") else pathlib.Path("rank_history.json")
    Q = a or [q.strip() for q in (pathlib.Path(__file__).parent / "keywords.txt").read_text("utf8").splitlines() if q.strip()]
    H = json.loads(f.read_text("utf8")) if f.exists() else {}
    now = {}
    for q in Q: now[q] = ours(search(q)); time.sleep(0.15)
    day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
    old = [d for d in sorted(H) if d < day]; prev = H[old[-1]] if old else {}
    print("키워드 | 순서 | 지난번", f"({old[-1]})" if old else "(기록 없음)", "| 글")
    for q in sorted(Q, key=lambda q: now[q][0][0] if now[q] else 999):
        n = now[q]; p = prev.get(q)
        b = "-" if p is None else (f"{p[0][0]}번째" if p else "없음")
        print(q, "|", f"{n[0][0]}번째" if n else "100위 밖", "|", b, "|", f"[{OUR[n[0][1]]}] {n[0][3]}" if n else "")
    H.setdefault(day, {}).update(now); f.write_text(json.dumps(H, ensure_ascii=False, indent=1), "utf8")

if __name__ == "__main__": main(sys.argv[1:])
