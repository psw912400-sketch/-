"""JPG 안에 촬영정보(EXIF·GPS·XMP·IPTC·주석)가 남아 있는지 파일 구조를 직접 읽어 검사. 사용: python3 check_metadata.py 사진폴더"""
import pathlib, sys


def segments(data):
    i = 2
    while i < len(data) and data[i] == 0xFF and data[i + 1] != 0xDA:
        size = int.from_bytes(data[i + 2:i + 4], "big")
        yield data[i + 1], data[i + 4:i + 2 + size]
        i += 2 + size


bad = 0
files = sorted(pathlib.Path(sys.argv[1]).rglob("*.jpg"))
for f in files:
    # APP0(JFIF)은 규격 표시일 뿐이라 허용, 나머지 APP1~15와 주석(FE)은 메타데이터로 봄
    found = [f"{m:02X}" for m, _ in segments(f.read_bytes()) if 0xE1 <= m <= 0xEF or m == 0xFE]
    if found:
        bad += 1
        print("남아 있음:", f.name, found)
print(f"검사 {len(files)}장, 메타데이터가 남은 사진 {bad}장")
sys.exit(bool(bad))
