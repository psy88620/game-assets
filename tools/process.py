"""AI가 그린 격자 시트를 진짜 도트 에셋으로 바꾼다.

1) 투명도 분포로 칸을 찾아 자르고  2) 목표 픽셀 크기로 줄이고
3) 공통 팔레트 색으로만 다시 칠하고  4) 반투명을 없앤다(0 또는 255).

사용:
  python tools/process.py SHEET.png OUT_DIR --grid 4x4 --size 32 --names a,b,c...
색은 저장소 루트의 palette.hex(모든 팩 공통)만 쓴다.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

ALPHA_CUT = 128      # 이 값보다 불투명하면 픽셀이 있는 것으로 본다
MARGIN = 1           # 에셋 가장자리 여백(픽셀)


def runs(profile, min_gap):
    """1차원 점유 배열에서 연속 구간 [start, end) 목록. min_gap보다 짧은 빈틈은 메운다."""
    spans, start, gap = [], None, 0
    for i, filled in enumerate(profile):
        if filled:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                spans.append((start, i - gap + 1))
                start, gap = None, 0
    if start is not None:
        spans.append((start, len(profile) - gap))
    return spans


def fit(spans, count, length):
    """구간 수가 기대와 다르면 같은 간격으로 나눈다."""
    if len(spans) == count:
        return spans
    step = length / count
    return [(round(i * step), round((i + 1) * step)) for i in range(count)]


def find_cells(img, cols, rows):
    alpha = img.getchannel("A").point(lambda a: 255 if a >= ALPHA_CUT else 0)
    w, h = img.size
    px = alpha.load()
    min_gap = max(4, min(w // cols, h // rows) // 12)
    row_prof = [any(px[x, y] for x in range(w)) for y in range(h)]
    cells = []
    for top, bottom in fit(runs(row_prof, min_gap), rows, h):
        col_prof = [any(px[x, y] for y in range(top, bottom)) for x in range(w)]
        for left, right in fit(runs(col_prof, min_gap), cols, w):
            cells.append((left, top, right, bottom))
    return cells


def to_pixels(img, box, size):
    cell = img.crop(box)
    bbox = cell.getchannel("A").point(lambda a: 255 if a >= ALPHA_CUT else 0).getbbox()
    if bbox is None:
        return None
    cell = cell.crop(bbox)
    side = max(cell.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(cell, ((side - cell.width) // 2, (side - cell.height) // 2))
    inner = size - 2 * MARGIN
    # 투명 가장자리의 검은색이 번지지 않도록 미리곱한 알파로 줄인다
    small = square.convert("RGBa").resize((inner, inner), Image.BOX).convert("RGBA")
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(small, (MARGIN, MARGIN))
    return out


def read_hex(path):
    """palette.hex(한 줄에 rrggbb 하나)를 RGB 튜플 목록으로."""
    lines = Path(path).read_text().split()
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in lines]


def load_palette(path):
    colors = read_hex(path)
    flat = [c for rgb in colors for c in rgb]
    holder = Image.new("P", (1, 1))
    holder.putpalette(flat + flat[:3] * (256 - len(colors)))
    return holder


def apply_palette(icon, holder):
    mask = icon.getchannel("A").point(lambda a: 255 if a >= ALPHA_CUT else 0)
    rgb = icon.convert("RGB").quantize(palette=holder, dither=Image.Dither.NONE).convert("RGB")
    out = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    out.paste(rgb, (0, 0), mask)
    return out


def preview(icons, path, scale=4, cols=8):
    """체크무늬 배경 위에 확대해 늘어놓은 미리보기."""
    size = icons[0].width * scale
    rows = (len(icons) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * size, rows * size))
    tile = 8
    for y in range(0, sheet.height, tile):
        for x in range(0, sheet.width, tile):
            shade = 58 if (x // tile + y // tile) % 2 else 44
            sheet.paste((shade, shade, shade + 8, 255), (x, y, x + tile, y + tile))
    for i, icon in enumerate(icons):
        big = icon.resize((size, size), Image.NEAREST)
        sheet.alpha_composite(big, ((i % cols) * size, (i // cols) * size))
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("out_dir")
    ap.add_argument("--grid", default="4x4", help="열x행")
    ap.add_argument("--size", type=int, default=32)
    ap.add_argument("--names", default="", help="쉼표로 구분한 파일 이름(칸 순서)")
    ap.add_argument("--palette", default=str(Path(__file__).resolve().parent.parent / "palette.hex"))
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    cols, rows = (int(n) for n in args.grid.lower().split("x"))
    img = Image.open(args.sheet).convert("RGBA")
    if img.getchannel("A").getextrema()[0] == 255:
        sys.exit("배경이 투명하지 않은 시트입니다. 투명 배경으로 다시 생성하세요.")

    cells = find_cells(img, cols, rows)
    icons = [to_pixels(img, box, args.size) for box in cells]
    empty = [i for i, icon in enumerate(icons) if icon is None]
    if empty:
        print(f"경고: 빈 칸 {empty}는 건너뜁니다.")
    names = [n.strip() for n in args.names.split(",") if n.strip()]

    holder = load_palette(args.palette)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    done = []
    for i, icon in enumerate(icons):
        if icon is None:
            continue
        name = names[i] if i < len(names) else f"{Path(args.sheet).stem}_{i:02d}"
        final = apply_palette(icon, holder)
        final.save(out / f"{name}.png")
        done.append(final)
    preview(done, out / "_preview.png", cols=cols)
    print(f"{len(done)}개 저장 → {out}")


if __name__ == "__main__":
    main()
