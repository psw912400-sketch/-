#!/usr/bin/env python3
"""완성된 패키지를 네이버 업로드 담당(Antigravity) 전달 형식으로 정리하고 검사한다.

사용법: make_handoff.py 패키지폴더 --category 카테고리 [--scope 작업범위] [--note 주의사항 ...]
- handoff.md, 편집지시서.md, 플레이스_새소식.txt를 전달 형식으로 다시 쓴다
- 현장 글은 --video 클립.mp4 와 --clip-text 설명.txt(첫 줄은 영상 제목)가 꼭 있어야 한다. video 폴더에 넣는다
- 원본사진 폴더는 패키지 옆의 <이름>_원본사진 폴더로 옮긴다
- 하나라도 맞지 않으면 ZIP을 만들지 않고 끝낸다
"""
import argparse, json, os, re, shutil, subprocess, sys, zipfile
BR = {"아이엠클리닝": ("psw2322", "010-7795-2322", "올바른종합환경", "010-4705-7970", "1310352893"),
      "올바른종합환경": ("pink123bird", "010-4705-7970", "아이엠클리닝", "010-7795-2322", "1871666364")}
ADDR = {"아이엠클리닝": "서울 송파구 가락로 171", "올바른종합환경": "경기 광명시 일직로99번길 28"}  # 플레이스 주소
a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("--category", required=True)
a.add_argument("--scope", default="신규 임시저장"); a.add_argument("--note", action="append", default=[])
a.add_argument("--video"); a.add_argument("--clip-text"); a.add_argument("--no-video", action="store_true", help="영상 없이 전달하기로 사용자가 정했을 때만")
a = a.parse_args(); P = os.path.abspath(a.dir); N = os.path.basename(P); base = os.path.dirname(P)
def rd(f): return open(f"{P}/{f}", encoding="utf-8-sig").read()
def wr(f, s): open(f"{P}/{f}", "w", encoding="utf8").write(s.strip() + "\n")
m = json.loads(rd("manifest.json")); blog, tel, other, otel, place = BR[m["brand"]]; err = []
old = rd("편집지시서.md")
if "전달 형식 v4" in old: sys.exit("이미 정리된 패키지입니다")
txt, htm = rd("붙여넣기용.txt"), rd("붙여넣기용.html"); imgs = sorted(os.listdir(P + "/images"))
nums = {f[:2]: f for f in imgs if f != "00_thumbnail.jpg"}
if "00_thumbnail.jpg" not in imgs: err.append("썸네일 없음")
if len(imgs) < 17: err.append(f"이미지 {len(imgs)}장: 썸네일과 배너를 포함해 17장 이상이어야 함")
for n, s in (("txt", txt), ("html", htm)):
    if re.findall(r"\[사진 (\d\d)\]", s) != sorted(nums) or len(nums) != len(imgs) - 1:
        err.append(f"{n}: 사진 표식과 images 파일이 1:1이 아님")
if m["blog_id"] != blog or m["banner_link"] != "tel:" + tel: err.append("manifest 블로그/전화가 업체와 다름")
if otel in txt + htm: err.append("다른 업체 전화번호가 섞임")
if not txt.startswith(m["title"]): err.append("txt 첫 줄이 제목과 다름")
for n, s in (("txt", txt), ("html", htm)):
    if "주차할 자리" not in s or "주차요금이 발생할 경우" not in s or "고객사 부담입니다" not in s: err.append(f"{n}: 주차 안내 문구 없음 (주차할 자리 필요, 주차요금이 발생할 경우 고객사 부담)")
ab = m["brand"] == "올바른종합환경"  # 여성기업 확인서는 올바른종합환경에만 있다
if ab and re.search("학교|교실|유치원|관공서|공공기관|시청|구청|주민센터|도서관|보건소", m["title"]) and "여성기업" not in txt: err.append("학교·관공서 글에 여성기업 안내 없음")
if not ab and re.search("여성 ?기업", txt + htm + (open(a.clip_text, encoding="utf8").read() if a.clip_text else "")): err.append("아이엠 글에 여성기업 문구가 들어 있음")
info = m.get("post_type") == "info"  # 정보 글은 앞쪽 전화번호 없이 배너만 쓴다
if not info and f'href="tel:{tel}"' not in htm: err.append("앞쪽 전화 링크 없음")
if not info and not a.video and not a.no_video: err.append("현장 글에 클립 영상이 없음 (--video, --clip-text)")
vid = vt = None
if a.video:
    vid = "video/" + os.path.basename(a.video)
    if not a.clip_text: err.append("클립 설명이 없음 (--clip-text)")
    else:
        vt = open(a.clip_text, encoding="utf8").read().strip()
        if otel in vt: err.append("클립 설명에 다른 업체 전화번호가 섞임")
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", a.video], capture_output=True, text=True, check=True).stdout)
    s = next(x for x in q["streams"] if x["codec_type"] == "video")
    if s["height"] <= s["width"] or float(q["format"]["duration"]) > 90: err.append("클립은 세로, 90초 이하여야 함")
    tags = {k.lower() for x in [q["format"], *q["streams"]] for k in x.get("tags", {})}
    if any(re.search("location|gps|make|model|creation|artist|comment", k) for k in tags): err.append(f"영상에 촬영정보가 남아 있음: {sorted(tags)}")
banner = nums[max(nums)]
if "배너" not in banner: err.append("마지막 사진이 배너가 아님")

def sec(h):
    r = re.search(rf"^## {re.escape(h)}\n(.*?)(?=^## |\Z)", old, re.M | re.S)
    return re.findall(r"^- (.+)$", r[1], re.M) if r else []
def exact(p):  # 본문에 있는 줄바꿈 그대로 옮긴다
    f = re.findall(r"\s+".join(map(re.escape, p.split())), txt.split("\n", 1)[1])  # 제목 줄은 빼고 센다
    if len(f) != 1: err.append(f"본문에서 {len(f)}번 나옴: {p}")
    return f[0] if f else p
def lst(ps): return "\n\n".join(f"{i}.\n```\n{exact(p)}\n```" for i, p in enumerate(ps, 1)) or "없음"
H, BO, Y, HB, HG = (sec(x) for x in ("굵은 소제목", "굵게", "굵게 + 연한 노란 배경", "굵게 + 연한 파란 배경", "굵게 + 연한 초록 배경"))
wr("편집지시서.md", f"""# 편집지시서 · {m['brand']} 블로그 (전달 형식 v4)

아래 문구는 본문에 한 번씩만 나옵니다. 상자 안 줄바꿈도 본문과 같습니다.

## 1. 굵게 (소제목)
{lst(H)}

## 2. 굵게
{lst(BO)}

## 3. 굵게 + 형광펜 (글씨는 검정)
### 연한 노란 배경 (#fff8b2)
{lst(Y)}

### 연한 파란 배경 (#d6eaff)
{lst(HB)}

### 연한 초록 배경 (#d9f5d6)
{lst(HG)}

## 4. 빈 줄 규칙
| 위치 | 빈 줄 |
|---|---|
| 썸네일과 첫 문장 사이 | 0줄 |
| 사진과 바로 아래 설명 사이 | 0줄 |
| 설명이 끝난 뒤 다음 사진 또는 소제목 앞 | 3~4줄 |
| 소제목 아래 | 1줄 |
| 설명 없이 이어지는 사진 사이 | 1줄 |

본문은 가운데 정렬입니다. 저장 전에 모바일 화면으로 확인합니다.

## 5. 전화 링크 ({1 if info else 2}곳)
| 위치 | 대상 | 링크 |
|---|---|---|
{"" if info else f"| 글 앞쪽, 인사말 아래 | `☎ {tel}` 글자 | `tel:{tel}` |{chr(10)}"}| 글 맨 아래, 태그 위 | `images/{banner}` 그림 | `tel:{tel}` |

## 6. 플레이스 지도
큰 지도 그림 없이 위치 아이콘, 업체명, 주소만 보이는 작은 카드형. 배너 아래 1줄 띄우고 첨부, 그 아래 1줄 띄우고 태그. 업체명과 주소: {m['brand']}, {ADDR[m['brand']]}

## 7. 사진
- 사진 설명은 사진 안에 이미 들어 있습니다. 사진 아래에 캡션을 다시 쓰지 않습니다.
- 사진을 자르거나 돌리지 않고, 로고도 추가하지 않습니다.
""")
vstep = f"""   - **동영상:** `{vid}`를 편집기의 **동영상 버튼**으로 직접 업로드해 [사진 01] 바로 다음, 첫 소제목 "{H[0]}" 바로 위에 1개만 넣습니다. 동영상 제목을 물으면 "{vt.splitlines()[0]}"로 적습니다. 업로드가 끝까지 처리된 뒤에 임시저장합니다. **대표는 썸네일 사진으로 유지**하고 영상으로 바꾸지 않습니다. 업로드가 안 되면 자리를 비워 두고 알려줍니다.
""" if vid and vt else ""
rows = "\n".join(f"| [사진 {k}] | images/{v} |" for k, v in sorted(nums.items()))
notes = "".join(f"- {x}\n" for x in a.note)
news = os.path.exists(P + "/플레이스_새소식.txt")
wr("handoff.md", f"""# 네이버 업로드 전달서 · {N}

## 1. 작업 정보
| 항목 | 내용 |
|---|---|
| 업체명 | {m['brand']} |
| 대상 블로그 | https://blog.naver.com/{blog} |
| 제목 | {m['title']} |
| 카테고리 | {a.category} |
| 작업 범위 | {a.scope} |
| 완료 상태 | **임시저장까지만. 발행 금지** |
| 전화번호 | {tel} |
| 전화 링크 | tel:{tel} ({"맨 아래 배너만" if info else "앞쪽 번호, 맨 아래 배너"}) |
| 썸네일(대표 사진) | images/00_thumbnail.jpg |
| 배너 | images/{banner} |
{f"| 동영상 | {vid} (1개) |{chr(10)}" if vid else ""}| 플레이스 지도 | {m['brand']}, {ADDR[m['brand']]} (https://m.place.naver.com/place/{place}) |
| 태그 | {txt.strip().splitlines()[-1]} |

## 2. 작업 순서
1. 로그인된 계정이 위 블로그인지 확인합니다. 다르면 멈추고 알립니다.
2. 임시저장 목록에서 같은 글이 있는지 먼저 확인합니다. 있으면 새로 만들지 않고 그 글을 고칩니다.
3. 제목과 카테고리를 넣고, 맨 위에 썸네일을 넣어 대표 사진으로 지정합니다.
4. `붙여넣기용.html`의 본문을 넣습니다. 서식이 깨지면 `붙여넣기용.txt`를 쓰고 `편집지시서.md`대로 꾸밉니다.
5. `[사진 01]` 표식 자리에 아래 표의 파일을 넣고 표식 글자는 지웁니다. 모든 사진은 편집기의 **사진 버튼으로 images 폴더의 파일을 직접 업로드**합니다. 사진 주소(URL)나 HTML의 img 태그로 붙여넣지 않습니다. 그렇게 넣으면 화면에는 보여도 검색 결과에 사진이 펼쳐지지 않을 수 있습니다.
{vstep}6. 전화 링크 {1 if info else 2}곳을 겁니다.
7. 배너 아래, 태그 위에 **우리 업체 플레이스**를 장소로 첨부합니다(작업 정보 표의 이름과 주소). 큰 지도 그림이 아니라 업체명과 주소만 한 줄로 보이는 **작은 카드형**으로 바꿉니다.
8. 임시저장한 뒤 다시 열어 사진 수{", 동영상 1개" if vid else ""}, 순서, 링크, 남은 표식이 없는지 확인합니다.

## 3. 사진 표식과 파일
| 본문 표식 | 파일 |
|---|---|
{rows}

## 4. 주의사항
- 발행, 예약 발행, 기존 글 삭제는 하지 않습니다. 발행은 사용자가 승인한 뒤에만 합니다.
- 같은 글을 임시저장으로 두 번 만들지 않습니다.
- {other}의 전화번호, 배너, 문구를 섞지 않습니다.
- 제목과 본문을 바꾸거나 늘리지 않습니다. 고칠 점이 보이면 고치지 말고 알려줍니다.
- 지도는 이름과 주소가 위 표와 모두 같은 곳만 1개 첨부합니다. 이름이 같은 다른 지역 업체가 있을 수 있습니다. 검색되지 않으면 넣지 말고 알려줍니다.
- 고객사나 작업 현장의 위치는 지도로 첨부하지 않습니다.
- 로그인, 인증번호, 보안문자는 사용자가 직접 처리합니다. 비밀번호를 묻거나 저장하지 않습니다.
{notes}
## 5. 끝난 뒤 알려줄 내용
임시저장 여부, 넣은 사진 수, {"동영상을 넣은 위치, " if vid else ""}전화 링크 {1 if info else 2}곳 확인 여부, 첨부한 지도의 업체명과 주소, 넣지 못했거나 달라진 부분
""" + ("""
## 6. 플레이스 새소식은 별도 작업
`플레이스_새소식.txt`는 스마트플레이스용입니다. 블로그 본문에 넣지 않습니다. 블로그 글이 발행된 뒤 따로 요청받았을 때만 작업합니다.
""" if news else ""))
if news:
    s = rd("플레이스_새소식.txt")
    t, b, pic = (re.search(rf"^\[{h}\]\n(.*?)(?=^\[|\Z)", s, re.M | re.S)[1].strip() for h in ("제목", "본문", "사진"))
    b = b.replace("(여기에 발행한 블로그 글 주소를 넣어주세요)", "{발행한 블로그 글 주소}")
    fs = "\n".join("images/" + nums[n] for n in re.findall(r"\d\d", pic))
    wr("플레이스_새소식.txt", f"""※ 플레이스용 원고입니다. 블로그에는 넣지 않습니다.
업체: {m['brand']} (https://m.place.naver.com/place/{place})
작업 시점: 블로그 글이 발행된 뒤, 등록 전 사용자 승인 필요
실제로 넣을 내용은 아래 제목, 본문, 사진뿐입니다.

[제목]
{t}

[본문]
{b}

[사진]
{fs}""")
if vid and vt:
    os.makedirs(P + "/video", exist_ok=True); shutil.copy(a.video, f"{P}/{vid}")
    wr("네이버클립_설명.txt", "※ 휴대폰 네이버 앱 클립에 올릴 때 쓰는 문구입니다. 블로그 본문에는 넣지 않습니다. 사용자가 직접 올립니다.\n\n" + vt)
wr("manifest.json", json.dumps({**m, "category": a.category, "scope": a.scope, "handoff_format": 4}, ensure_ascii=False, indent=2))
if re.search(r"chatgpt|사이드패널|chrome|크롬", "".join(rd(f) for f in os.listdir(P) if os.path.isfile(f"{P}/{f}")), re.I): err.append("특정 도구 전용 문구가 남아 있음")
if err: sys.exit("전달 불가\n- " + "\n- ".join(err))
if os.path.isdir(P + "/원본사진"): shutil.move(P + "/원본사진", f"{base}/{N}_원본사진")
# ZIP과 그 안의 폴더 이름은 사용자가 알아보기 쉽게 글 제목으로 한다(고친 판은 뒤에 _v2처럼 붙임)
T = re.sub(r'[\\/:*?"<>|]', "", m["title"]).strip() + (f"_v{m['version']}" if m["version"] > 1 else "")
z = f"{base}/{T}.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for d, _, fs in os.walk(P):
        for x in sorted(fs): f.write(os.path.join(d, x), os.path.join(T, os.path.relpath(os.path.join(d, x), P)))
# 촬영정보(GPS 포함)가 남은 ZIP은 전달하지 않는다
if subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos/check_metadata.py"), z]).returncode:
    os.remove(z)
    sys.exit("전달 불가\n- 사진에 메타데이터가 남아 있어 ZIP을 지웠습니다")
print("통과:", z, f"/ images {len(imgs)}개, 영상 {1 if vid else 0}개, 소제목 {len(H)}, 굵게 {len(BO)}, 형광펜 노랑 {len(Y)} 파랑 {len(HB)} 초록 {len(HG)}")
