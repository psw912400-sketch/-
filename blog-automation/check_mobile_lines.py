"""휴대폰에서 줄이 어색하게 끊길 만한 긴 줄을 찾습니다. 사용: python3 check_mobile_lines.py 원고.txt [...]

원고 형식: 소제목은 "■ "로 시작, **굵게**, ==형광펜==, [사진 줄]은 검사하지 않음.
한글 1, 띄어쓰기 0.3, 영문·숫자·기호 0.55로 세어 본문 20, 소제목 16을 넘으면 표시합니다.
"""
import re, sys

BODY, HEAD = 20, 16  # 아이폰 네이버 앱에서 본문 약 24가 한 줄. 굵은 글씨와 작은 화면을 위해 여유를 둠


def width(s):
    return sum(1 if "\u1100" <= c <= "\ud7ff" else .3 if c == " " else .55 for c in s)


bad = 0
for f in sys.argv[1:]:
    for n, line in enumerate(open(f, encoding="utf-8-sig"), 1):
        t = re.sub(r"\*\*|==(?:[파초]\|)?", "", line.rstrip())
        if not t or t[0] in "[#":
            continue
        head = t.startswith("■ ")
        t = t.removeprefix("■ ")
        if width(t) > (HEAD if head else BODY):
            bad += 1
            print(f"{f.split('/')[-1]}:{n} {'소제목' if head else '본문'} {width(t):.1f}  {t}")
print("긴 줄", bad, "개")
sys.exit(bool(bad))
