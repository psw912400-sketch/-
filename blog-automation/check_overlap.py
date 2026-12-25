"""새 원고가 두 블로그의 기존 글과 얼마나 겹치는지 확인합니다. 읽기만 합니다.

python3 -I check_overlap.py 붙여넣기용.txt [제외할 글번호]
python3 -I check_overlap.py 블로그ID/글번호
같은 줄(공백·문장부호 무시, 10자 이상)과 두 줄 이상 이어지는 같은 문단을 셉니다. 네이버의 판정 기준이 아니라 원고 점검용입니다.
"""
import html, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BLOGS = {"pink123bird": "올바른종합환경", "psw2322": "아이엠클리닝"}
COUNT = 15


def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=20).read().decode("utf8", "ignore")


def norm(s):
    return re.sub(r"[\W_]+", "", s)


def keep(lines):
    return [x.strip("\u200b\ufeff ") for x in lines if len(norm(x)) >= 10 and not re.match(r"\s*(\[사진|#)", x)]


def post(blog, no):
    s = get(f"https://blog.naver.com/PostView.naver?blogId={blog}&logNo={no}")
    s = s[s.find("se-main-container"):]
    return keep(html.unescape(re.sub(r"<[^>]+>", "", p)) for p in re.findall(r'<p class="se-text-paragraph.*?</p>', s, re.S))


def recent(blog):
    s = get(f"https://blog.naver.com/PostTitleListAsync.naver?blogId={blog}&currentPage=1&categoryNo=0&countPerPage={COUNT}")
    return [(blog, n, urllib.parse.unquote_plus(t)) for n, t in re.findall(r'"logNo":"(\d+)","title":"([^"]*)', s)]


def main():
    src, skip = sys.argv[1], set(sys.argv[2:])
    m = re.fullmatch(r"(\w+)/(\d+)", src)
    if m:
        mine = post(*m.groups()); skip.add(m[2])
    else:
        mine = keep(open(src, encoding="utf8").read().split("\n"))
    if not mine:
        sys.exit("비교할 본문이 없습니다")
    posts = [p for b in BLOGS for p in recent(b) if p[1] not in skip]
    with ThreadPoolExecutor(6) as ex:
        bodies = list(ex.map(lambda p: post(p[0], p[1]), posts))
    empty = [p[1] for p, b in zip(posts, bodies) if not b]
    out = []
    for p, body in zip(posts, bodies):
        have = {norm(x) for x in body}
        hit = [norm(x) in have for x in mine]
        run = best = 0
        for h in hit:
            run = run + 1 if h else 0
            best = max(best, run)
        out.append((sum(hit), best, p, [x for x, h in zip(mine, hit) if h]))
    out.sort(key=lambda r: r[:2], reverse=True)
    print(f"본문 {len(mine)}줄, 비교한 글 {len(posts)}편, 본문을 못 읽은 글 {len(empty)}편 {empty}")
    for n, best, (b, no, t), lines in out[:6]:
        if n:
            print(f"{n / len(mine):4.0%} {n}줄 (연속 {best}줄) {BLOGS[b]} {no} {t}")
            for x in lines[:12]:
                print("      ", x)


main()
