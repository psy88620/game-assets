"""AI가 그린 격자 시트를 진짜 도트 에셋으로 바꾼다.

1) 투명도 분포로 칸을 찾아 자르고  2) 목표 픽셀 크기로 줄이고
3) 공통 팔레트 색으로만 다시 칠하고  4) 반투명을 없앤다(0 또는 255).

사용:
  python tools/process.py SHEET.png OUT_DIR --grid 4x4 --size 32 --names a,b,c...
색은 저장소 루트의 palette.hex(모든 팩 공통)만 쓴다.
"""
import argparse
import sys
from collections import Counter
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


def key_out(img, key, tol):
    """배경색(key)과 RGB 거리 tol 안의 픽셀을 완전 투명으로. 가장자리의 섞인 색은
    나중에 mode 축소에서 소수라 대부분 사라진다."""
    tol2 = tol * tol
    out = Image.new("RGBA", img.size)
    out.putdata([
        (0, 0, 0, 0) if sum((a - b) ** 2 for a, b in zip(p[:3], key)) <= tol2 else p
        for p in getattr(img, "get_flattened_data", img.getdata)()
    ])
    return out


def crop_content(img, box):
    """칸을 잘라 내용이 있는 부분만 남긴다. 빈 칸이면 None."""
    cell = img.crop(box)
    bbox = cell.getchannel("A").point(lambda a: 255 if a >= ALPHA_CUT else 0).getbbox()
    return cell.crop(bbox) if bbox else None


def to_pixels(crop, side, size, anchor, method, palette, margin=MARGIN):
    """원본 크기 side×side 캔버스에 놓은 뒤 size×size로 줄인다.
    side가 같으면 배율도 같다. anchor=bottom이면 발이 바닥에 닿게.
    method=average: 칸의 색을 평균(부드러움, 아이콘용)
    method=mode: 원본에서 먼저 팔레트 색으로 바꾸고 칸마다 가장 많은 색(또렷함, 가는 선이 많은 캐릭터용)"""
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    y = side - crop.height if anchor == "bottom" else (side - crop.height) // 2
    canvas.paste(crop, ((side - crop.width) // 2, y))
    inner = size - 2 * margin
    if method == "mode":
        small = mode_downscale(apply_palette(canvas, palette), inner)
    else:
        # 투명 가장자리의 검은색이 번지지 않도록 미리곱한 알파로 줄인다
        small = canvas.convert("RGBa").resize((inner, inner), Image.BOX).convert("RGBA")
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(small, (margin, margin))
    return out


def mode_downscale(img, target):
    """img(색이 이미 팔레트로 정리됨)를 target×target으로. 각 칸에서 가장 많은 불투명 색,
    칸의 절반 이상이 투명이면 투명."""
    side = img.width
    px = img.load()
    edges = [i * side // target for i in range(target + 1)]
    out = Image.new("RGBA", (target, target), (0, 0, 0, 0))
    for ty in range(target):
        for tx in range(target):
            counts = Counter()
            area = 0
            for y in range(edges[ty], edges[ty + 1]):
                for x in range(edges[tx], edges[tx + 1]):
                    area += 1
                    p = px[x, y]
                    if p[3]:
                        counts[p] += 1
            if counts and sum(counts.values()) * 2 >= area:
                out.putpixel((tx, ty), counts.most_common(1)[0][0])
    return out


def read_hex(path):
    """palette.hex(한 줄에 rrggbb 하나)를 RGB 튜플 목록으로."""
    lines = Path(path).read_text().split()
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in lines]


def to_lab(rgb):
    """sRGB(0-255) → CIELAB. 사람 눈에 가까운 색 거리를 재기 위해 쓴다."""
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z)]
    return (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))


def load_palette(path):
    """[(rgb, lab), ...] — 색마다 Lab 값을 미리 계산해 둔다."""
    return [(rgb, to_lab(rgb)) for rgb in read_hex(path)]


def nearest(rgb, palette):
    lab = to_lab(rgb)
    return min(palette, key=lambda p: sum((a - b) ** 2 for a, b in zip(lab, p[1])))[0]


def apply_palette(icon, palette):
    """불투명 픽셀은 Lab 거리로 가장 가까운 팔레트 색, 나머지는 완전 투명."""
    cache = {}
    out = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    pixels = [
        (*cache.setdefault(p[:3], nearest(p[:3], palette)), 255) if p[3] >= ALPHA_CUT else (0, 0, 0, 0)
        for p in getattr(icon, "get_flattened_data", icon.getdata)()
    ]
    out.putdata(pixels)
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
    ap.add_argument("--uniform", action="store_true",
                    help="시트 전체에 같은 배율(캐릭터끼리 크기 비율 유지). 기본은 칸마다 꽉 채움")
    ap.add_argument("--anchor", choices=["center", "bottom"], default="center",
                    help="bottom: 발이 바닥에 닿도록 아래 정렬(캐릭터용)")
    ap.add_argument("--method", choices=["average", "mode"], default="average",
                    help="mode: 색을 섞지 않고 칸마다 가장 많은 색(캐릭터용)")
    ap.add_argument("--margin", type=int, default=MARGIN, help="가장자리 여백(타일은 0)")
    ap.add_argument("--key", metavar="RRGGBB",
                    help="투명 배경을 못 만드는 모델용: 이 단색 배경을 지운다(예: ff00ff)")
    ap.add_argument("--key-tol", type=int, default=110, help="--key 색과 이 거리 안이면 지운다")
    ap.add_argument("--palette", default=str(Path(__file__).resolve().parent.parent / "palette.hex"))
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    cols, rows = (int(n) for n in args.grid.lower().split("x"))
    img = Image.open(args.sheet).convert("RGBA")
    if args.key:
        img = key_out(img, tuple(int(args.key[i:i + 2], 16) for i in (0, 2, 4)), args.key_tol)
    if img.getchannel("A").getextrema()[0] == 255:
        sys.exit("배경이 투명하지 않은 시트입니다. 투명 배경으로 생성하거나 --key로 배경색을 지정하세요.")

    palette = load_palette(args.palette)
    crops = [crop_content(img, box) for box in find_cells(img, cols, rows)]
    biggest = max(max(c.size) for c in crops if c)
    icons = [
        to_pixels(c, biggest if args.uniform else max(c.size), args.size, args.anchor,
                  args.method, palette, args.margin)
        if c else None
        for c in crops
    ]
    empty = [i for i, icon in enumerate(icons) if icon is None]
    if empty:
        print(f"경고: 빈 칸 {empty}는 건너뜁니다.")
    names = [n.strip() for n in args.names.split(",") if n.strip()]

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    done = []
    for i, icon in enumerate(icons):
        if icon is None:
            continue
        name = names[i] if i < len(names) else f"{Path(args.sheet).stem}_{i:02d}"
        final = apply_palette(icon, palette)
        final.save(out / f"{name}.png")
        done.append(final)
    preview(done, out / "_preview.png", cols=cols)
    print(f"{len(done)}개 저장 → {out}")


if __name__ == "__main__":
    main()
