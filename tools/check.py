"""packs/ 아래 모든 에셋이 규칙을 지키는지 검사한다. 위반이 있으면 종료 코드 1.

규칙: RGBA, 허용된 크기, 알파는 0 또는 255만, 불투명 픽셀은 palette.hex 색만, 빈 이미지 금지.
사용: python tools/check.py
"""
import sys
from pathlib import Path

from PIL import Image

from process import read_hex

ROOT = Path(__file__).resolve().parent.parent
SIZES = {"icons": (32, 32), "characters": (32, 32), "tiles": (16, 16), "backgrounds": None, "effects": (32, 32), "objects": (32, 32), "ui": (32, 32), "buildings": (64, 64), "bosses": (64, 64), "portraits": (64, 64)}
# 팩 기본 크기와 다르게 그리는 묶음(바닥 장판·날씨 조각·글자 그림)
GROUP_SIZES = {"telegraph_circle": (64, 64), "telegraph_cone": (64, 64), "telegraph_line": (64, 16), "weather_fog": (64, 32),
               "weather_firefly": (16, 16), "weather_leaf": (16, 16), "weather_petal": (16, 16), "weather_splash": (16, 16),
               "words": None}


def check_file(path: Path, palette: set, size: tuple | None) -> list[str]:
    img = Image.open(path)
    if img.mode != "RGBA":
        return [f"RGBA가 아님({img.mode})"]
    errors = []
    if size and img.size != size:
        errors.append(f"크기 {img.size} ≠ {size}")
    pixels = list(getattr(img, "get_flattened_data", img.getdata)())   # Pillow 12+ / 이전 버전
    if any(0 < p[3] < 255 for p in pixels):
        errors.append("반투명 픽셀 있음")
    opaque = [p[:3] for p in pixels if p[3] == 255]
    if not opaque:
        errors.append("빈 이미지")
    stray = {c for c in opaque if c not in palette}
    if stray:
        errors.append(f"팔레트 밖 색 {len(stray)}개")
    return errors


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    palette = set(read_hex(ROOT / "palette.hex"))
    failures, total = 0, 0
    for pack, size in SIZES.items():
        for path in sorted((ROOT / "packs" / pack).rglob("*.png")):
            if path.name.startswith("_"):   # _preview.png 같은 보조 파일은 제외
                continue
            total += 1
            for err in check_file(path, palette, GROUP_SIZES.get(path.parent.name, size)):
                failures += 1
                print(f"✗ {path.relative_to(ROOT)}: {err}")
    print(f"{total}개 검사, 문제 {failures}건")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
