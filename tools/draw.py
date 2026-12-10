"""AI 없이 코드로 찍는 도트: 던전 타일 16px, 훈련용 허수아비·열린 상자 32px, 성 배경 440×225.

모든 색은 palette.hex의 번호로만 칠한다(아래 C의 이름). 다시 만들기: python tools/draw.py
타일은 16px 주기로 무늬를 정해 이어 붙여도 이음새가 맞는다.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

from process import read_hex

ROOT = Path(__file__).resolve().parent.parent
PAL = read_hex(ROOT / "palette.hex")
# 팔레트 번호에 붙인 이름
C = dict(ink=0, dusk=1, stone=2, ash=3, fog=4, bone=5, bark=6, wood=7, oak=8, straw=9,
         wine=10, red=11, coral=12, amber=13, gold=14, cream=15, moss=16, leaf=17, lime=18, sprout=19,
         deep=20, teal=21, navy=22, blue=23, sky=24, ice=25, plum=26, violet=27, lilac=28, skin=29, clay=30, rose=31)


class Grid:
    """팔레트 번호 격자. None은 투명."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.set(i, j, c)

    def disc(self, cx, cy, r, c):
        for j in range(self.h):
            for i in range(self.w):
                if (i + 0.5 - cx) ** 2 + (j + 0.5 - cy) ** 2 <= r * r:
                    self.set(i, j, c)

    def outline(self, c=C["ink"]):
        """불투명한 곳 둘레(상하좌우)의 투명 칸을 c로."""
        add = [(x, y) for y in range(self.h) for x in range(self.w) if self.p[y][x] is None and any(
            self.get(x + dx, y + dy) is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in add:
            self.p[y][x] = c
        return self

    def copy(self):
        g = Grid(self.w, self.h)
        g.p = [row[:] for row in self.p]
        return g

    def image(self):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x] is not None:
                    img.putpixel((x, y), PAL[self.p[y][x]] + (255,))
        return img

    def save(self, rel):
        path = ROOT / "packs" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        self.image().save(path)
        print("✓", path.relative_to(ROOT))


def h(x, y, s=0):
    """좌표로 정해지는 의사 난수(0~1). 16 주기로 감아서 타일 이음새를 맞춘다."""
    v = math.sin((x % 16) * 12.9898 + (y % 16) * 78.233 + s * 37.719) * 43758.5453
    return v - math.floor(v)


# ── 타일 16px ──
def floor():
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            band = (y // 8) % 2
            seam = y % 8 == 7 or (x + band * 4) % 8 == 7
            c = C["ink"] if seam else C["dusk"]
            if not seam and (y % 8 == 0 or (x + band * 4) % 8 == 0) and h(x, y) < 0.5:
                c = C["stone"]               # 돌판 위·왼쪽 가장자리 밝게
            elif not seam and h(x, y, 1) < 0.06:
                c = C["stone"]
            g.set(x, y, c)
    return g


def wall():
    g = Grid(16, 16)
    for y in range(16):
        row = y // 4
        for x in range(16):
            if y % 4 == 3 or (x + (row % 2) * 4) % 8 == 7:
                c = C["dusk"]
            elif y % 4 == 0:
                c = C["ash"]
            else:
                c = C["stone"] if h(x, y, 2) > 0.08 else C["ash"]
            g.set(x, y, c)
    return g


def corridor():
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            r = h(x, y, 3)
            g.set(x, y, C["wood"] if r < 0.12 else C["ink"] if r > 0.9 else C["bark"])
    return g


def water():
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            wave = (y + round(1.4 * math.sin(x * 2 * math.pi / 16))) % 8
            c = C["blue"] if wave == 0 else C["navy"]
            if wave == 0 and (x * 5 + y) % 16 < 3:
                c = C["sky"]
            g.set(x, y, c)
    return g


def with_object(base, draw):
    """바닥 타일 위에 물건을 그리고 물건 둘레에 테두리."""
    obj = Grid(16, 16)
    draw(obj)
    obj.outline()
    g = base.copy()
    for y in range(16):
        for x in range(16):
            if obj.p[y][x] is not None:
                g.p[y][x] = obj.p[y][x]
    return g


def spikes():
    def draw(o):
        for cx in (4, 11):
            for cy in (5, 12):
                o.set(cx, cy - 3, C["fog"])
                for i, c in zip((-1, 0, 1), (C["ash"], C["fog"], C["stone"])):
                    o.set(cx + i, cy - 2, c)
                    o.set(cx + i, cy - 1, C["ash"] if i < 1 else C["stone"])
                o.rect(cx - 1, cy, 3, 1, C["dusk"])
    return with_object(floor(), draw)


def brazier():
    def draw(o):
        o.rect(4, 9, 8, 1, C["oak"])          # 테두리
        o.rect(5, 10, 6, 2, C["wood"])         # 그릇
        o.rect(6, 12, 4, 1, C["bark"])
        o.rect(5, 13, 1, 2, C["bark"]); o.rect(10, 13, 1, 2, C["bark"])   # 다리
        for x in range(5, 11):                 # 숯
            o.set(x, 8, C["red"] if x % 2 else C["amber"])
        o.rect(5, 7, 6, 1, C["amber"])
        o.rect(6, 5, 4, 2, C["gold"])
        o.set(6, 6, C["amber"]); o.set(9, 5, C["amber"])
        o.rect(7, 4, 2, 1, C["cream"])
        o.set(7, 3, C["cream"])
    return with_object(floor(), draw)


# ── 허수아비 32px (옆모습, 발밑 가운데 기준) ──
def dummy_upright():
    g = Grid(32, 32)
    g.rect(10, 29, 12, 1, C["wood"]); g.rect(9, 30, 14, 1, C["bark"])          # 받침
    g.rect(14, 20, 4, 9, C["wood"]); g.rect(14, 20, 1, 9, C["oak"]); g.rect(17, 20, 1, 9, C["bark"])  # 기둥
    g.rect(4, 12, 24, 2, C["straw"]); g.rect(4, 13, 24, 1, C["oak"])          # 팔(가로대)
    for x in (6, 25):
        g.rect(x, 12, 1, 2, C["bark"])
    for x, y in ((3, 11), (3, 13), (2, 12), (28, 11), (28, 13), (29, 12)):    # 끝에 삐져나온 짚
        g.set(x, y, C["gold"])
    g.rect(10, 10, 12, 11, C["straw"]); g.rect(20, 10, 2, 11, C["oak"]); g.rect(10, 20, 12, 1, C["oak"])  # 몸통 자루
    for y in range(11, 19, 2):
        g.set(12, y, C["oak"])                 # 꿰맨 자국
    g.rect(10, 18, 12, 1, C["bark"])           # 허리 끈
    g.disc(15.5, 14.5, 3.2, C["red"]); g.disc(15.5, 14.5, 2.1, C["bone"]); g.disc(15.5, 14.5, 1.0, C["red"])  # 과녁
    g.rect(13, 9, 6, 1, C["bark"])             # 목 끈
    g.disc(16, 5, 4.6, C["straw"])             # 머리 자루
    for y in range(1, 9):
        for x in range(18, 21):
            if g.get(x, y) == C["straw"] and x >= 19:
                g.set(x, y, C["oak"])
    g.set(14, 5, C["ink"]); g.set(17, 5, C["ink"]); g.rect(14, 7, 4, 1, C["oak"])   # 눈·입
    for x, y in ((14, 0), (16, 0), (18, 1)):
        g.set(x, y, C["gold"])
    return g


def lean(src, dx):
    """기둥 위(행 20 위)를 뒤로 젖힘: 위로 갈수록 dx까지 오른쪽으로 민다."""
    g = Grid(32, 32)
    for y in range(32):
        s = round(dx * max(0, 20 - y) / 20)
        for x in range(32):
            c = src.get(x - s, y)
            if c is not None:
                g.p[y][x] = c
    return g


def down(src):
    """시계 방향으로 눕혀(머리가 오른쪽) 바닥에 붙임."""
    g = Grid(32, 32)
    # 시계 방향 90°: (x, y) → (31 - y, x). 테두리 1칸을 남기고 맨 아래(30행)에 닿게
    pts = [(31 - y, x, src.p[y][x]) for y in range(32) for x in range(32) if src.p[y][x] is not None]
    maxy = max(y for _, y, _ in pts)
    for x, y, c in pts:
        g.set(x, y + 30 - maxy, c)
    return g


def chest_open():
    """basics/treasure_chest의 뚜껑(4~12행)을 들어 올리고 속에 금화를 채운다."""
    src = Image.open(ROOT / "packs/icons/basics/treasure_chest.png").convert("RGBA")
    idx = {p: i for i, p in enumerate(PAL)}
    base = Grid(32, 32)
    for y in range(32):
        for x in range(32):
            p = src.getpixel((x, y))
            if p[3]:
                base.p[y][x] = idx[p[:3]]
    g = Grid(32, 32)
    for y in range(13, 32):                    # 몸통은 그대로
        g.p[y] = base.p[y][:]
    for y in range(9, 13):                     # 속: 어둡게, 위에 금화
        for x in range(2, 30):
            if base.get(x, 13) is not None:
                g.set(x, y, C["ink"])
    for x in range(4, 28):
        if g.get(x, 12) == C["ink"]:
            g.set(x, 12, C["gold"] if x % 3 else C["cream"])
            if 8 < x < 24:
                g.set(x, 11, C["gold"] if x % 2 else C["amber"])
    for y in range(4, 13):                     # 뚜껑을 5칸 위로, 납작하게(짝수 행만)
        if y % 2 == 0 or y > 10:
            ny = 4 + (y - 4) // 2 - 3 if y <= 10 else y - 5
            for x in range(32):
                if base.p[y][x] is not None:
                    g.set(x, max(0, ny), base.p[y][x])
    return g


# ── 배경 440×225 (2배로 그리면 800×450 무대 + 좌우 흔들림 여유 40px). 땅선 180행 ──
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def castle_night():
    W, H, GROUND = 440, 225, 180
    g = Grid(W, H)
    stops = [(0, C["ink"]), (70, C["plum"]), (150, C["navy"])]
    for y in range(GROUND):
        for x in range(W):
            c = stops[-1][1]
            for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
                if y0 <= y < y1:
                    t = (y - y0) / (y1 - y0)
                    c = c1 if t * 16 > BAYER[y % 4][x % 4] else c0
            g.set(x, y, c)
    rnd = random.Random(7)
    for _ in range(140):                       # 별
        x, y = rnd.randrange(W), rnd.randrange(110)
        g.set(x, y, rnd.choice([C["ash"], C["ash"], C["fog"], C["bone"]]))
    for x, y in ((60, 20), (190, 34), (300, 14), (408, 58)):   # 반짝이는 큰 별
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            g.set(x + dx, y + dy, C["bone"] if (dx, dy) == (0, 0) else C["fog"])
    g.disc(352, 40, 14, C["fog"]); g.disc(349, 37, 12, C["bone"])            # 달
    for cx, cy, r in ((356, 44, 2.5), (346, 33, 1.6), (358, 34, 1.4)):
        g.disc(cx, cy, r, C["fog"])
    for x in range(W):                         # 먼 언덕
        top = int(150 + 7 * math.sin(x / 37) + 4 * math.sin(x / 13 + 1))
        for y in range(top, GROUND):
            g.set(x, y, C["plum"])
    def tower(x, w, top, roof):
        g.rect(x, top, w, 160 - top, C["dusk"])
        for i in range(0, w, 4):
            g.rect(x + i, top - 3, 2, 3, C["dusk"])
        if roof:
            for j in range(roof):
                g.rect(x + w // 2 - (j * w) // (2 * roof) - 1, top - 3 - roof + j, (j * w) // roof + 2, 1, C["dusk"])
        for wy in range(top + 6, 150, 14):     # 불 켜진 창
            if (x + wy) % 3:
                g.rect(x + w // 2 - 1, wy, 2, 3, C["gold"] if (x * wy) % 5 else C["amber"])
    g.rect(232, 118, 110, 42, C["dusk"])       # 먼 성
    for x0 in range(232, 342, 8):
        g.rect(x0, 114, 4, 4, C["dusk"])
    for args in ((222, 16, 92, 14), (262, 12, 80, 12), (300, 14, 70, 16), (338, 16, 96, 12), (40, 12, 112, 10), (70, 10, 124, 0)):
        tower(*args)
    # 앞 성벽: 총안(위가 들쭉날쭉) + 벽돌
    for y in range(126, GROUND):
        for x in range(W):
            if y < 140 and (x % 26) >= 16:
                continue
            row, top = (y - 140) // 6 if y >= 140 else -1, y in (126, 140)
            if top:
                c = C["ash"]
            elif y >= 140 and ((y - 140) % 6 == 5 or (x + (row % 2) * 7) % 14 == 13):
                c = C["dusk"]
            elif y < 140 and (x % 26 in (0, 15) or y == 139):
                c = C["dusk"]
            else:
                r = h(x // 14, (y - 140) // 6, 5)
                c = C["dusk"] if r < 0.12 else C["stone"]
                if y >= 140 and (y - 140) % 6 == 0:
                    c = C["ash"] if r > 0.3 else c
            g.set(x, y, c)
    for bx in (78, 368):                       # 깃발
        g.rect(bx - 3, 141, 24, 2, C["wood"])
        for y in range(143, 176):
            for x in range(bx, bx + 18):
                notch = y > 168 and abs(x - (bx + 8.5)) < (y - 168) * 1.3
                if not notch:
                    g.set(x, y, C["wine"] if x >= bx + 15 else C["red"])
        for dy in range(-3, 4):
            w = 3 - abs(dy)
            g.rect(bx + 9 - w, 156 + dy, 2 * w, 1, C["gold"])
    for y in range(GROUND, H):                 # 바닥 돌
        for x in range(W):
            if y in (GROUND, GROUND + 1):
                c = C["ash"] if y == GROUND else C["stone"]
            elif (y - GROUND) % 14 == 13 or (x + ((y - GROUND) // 14 % 2) * 18) % 36 == 35:
                c = C["ink"]
            else:
                c = C["dusk"]
                if y > 205 and (y - 205) * 16 / 20 > BAYER[y % 4][x % 4]:
                    c = C["ink"]
            g.set(x, y, c)
    return g


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name, fn in (("floor", floor), ("wall", wall), ("corridor", corridor), ("water", water), ("spikes", spikes), ("brazier", brazier)):
        fn().save(f"tiles/dungeon/{name}.png")
    up = dummy_upright()
    up.copy().outline().save("characters/props/training_dummy.png")
    lean(up, 2).outline().save("characters/props/training_dummy_hit.png")
    lean(up, 5).outline().save("characters/props/training_dummy_hit2.png")
    down(up).outline().save("characters/props/training_dummy_down.png")
    chest_open().save("icons/extras/chest_open.png")
    castle_night().save("backgrounds/castle/castle_night.png")


if __name__ == "__main__":
    main()
