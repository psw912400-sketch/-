"""사진(JPG·PNG)에 촬영정보(EXIF·GPS·XMP·IPTC·주석)가 남아 있는지 파일 구조를 직접 읽어 검사.

사용: python3 check_metadata.py 폴더_또는_ZIP [...]   남은 사진이 있거나 검사할 수 없는 파일이 있으면 실패(종료 코드 1)
"""
import pathlib, sys, zipfile

EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic")


def leftovers(d):
    found = []
    if d[:2] == b"\xff\xd8":
        i = 2
        while d[i] == 0xFF and d[i + 1] != 0xDA:
            m, size = d[i + 1], int.from_bytes(d[i + 2:i + 4], "big")
            # APP0(JFIF)은 규격 표시일 뿐이라 허용
            if 0xE1 <= m <= 0xEF or m == 0xFE:
                found.append(f"{m:02X}")
            i += 2 + size
    elif d[:8] == b"\x89PNG\r\n\x1a\n":
        i = 8
        while i < len(d):
            size, t = int.from_bytes(d[i:i + 4], "big"), d[i + 4:i + 8].decode("latin1")
            if t in ("tEXt", "zTXt", "iTXt", "eXIf", "tIME"):
                found.append(t)
            i += 12 + size
    else:
        found.append("검사할 수 없는 형식")
    return found


def files(p):
    if p.is_dir():
        for f in sorted(p.rglob("*")):
            if f.suffix.lower() in EXT:
                yield f.name, f.read_bytes()
    else:
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if n.lower().endswith(EXT):
                    yield n, z.read(n)


fail = False
for arg in sys.argv[1:]:
    n = bad = 0
    for name, data in files(pathlib.Path(arg)):
        n += 1
        if r := leftovers(data):
            bad += 1
            print("남아 있음:", name, r)
    print(f"{pathlib.Path(arg).name}: 검사 {n}장, 메타데이터가 남은 사진 {bad}장")
    fail |= bool(bad) or n == 0
sys.exit(fail)
