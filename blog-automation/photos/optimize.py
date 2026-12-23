"""블로그 게시용 사진 최적화: 크기 축소, 촬영정보(EXIF·GPS) 제거, 용량 제한.

사용: python3 optimize.py 원본.jpg 출력.jpg [--crop 왼,위,오른,아래(0~1 비율)] [--width 1280] [--kb 230]
원본 파일은 바꾸지 않습니다. 용량 안에서 가장 좋은 화질을 고르고, 화질 70 아래로는 내리지 않습니다.
"""
import argparse, io, pathlib
from PIL import Image, ImageFilter, ImageOps


def encode(im, kb, best=86, floor=70):
    for q in range(best, floor - 1, -2):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= kb * 1024:
            break
    return buf.getvalue(), q


def optimize(src, dst, crop=None, width=1280, kb=230):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if crop:
        im = im.crop([round(c * s) for c, s in zip(crop, im.size * 2)])
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=45, threshold=3))
    clean = Image.new("RGB", im.size)  # 메타데이터 없이 픽셀만 복사
    clean.paste(im)
    data, q = encode(clean, kb)
    pathlib.Path(dst).write_bytes(data)
    return clean.size, len(data) // 1024, q


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--crop", type=lambda s: [float(v) for v in s.split(",")])
    p.add_argument("--width", type=int, default=1280); p.add_argument("--kb", type=int, default=230)
    a = p.parse_args()
    print(a.dst, *optimize(a.src, a.dst, a.crop, a.width, a.kb))
