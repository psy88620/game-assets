"""AI 없이 코드로 찍는 마을 지형·배경: python tools/draw_town.py

- tiles/road   돌길 오토타일 13장 + 돌길 바탕 (돌길 안쪽, 풀 바깥) (16px)
- tiles/town   마을 바닥·실내·다리·울타리 14장 (16px, 이어 붙여도 이음새 맞음)
- backgrounds/village  마을 낮·저녁·밤 (440×225, 땅선 180행 — 성 배경과 같은 규격)

모든 색은 palette.hex 번호(draw.py의 C)만 쓴다.
"""
import math
import random
import sys

from draw import BAYER, C, Grid, h
from draw_ui import TILES, grass_px, terrain


def cobble_px(x, y):
    """돌 4×4(줄마다 2칸 엇갈림), 이음새 줄은 어둡게, 돌마다 밝기 다름. 16 주기"""
    row = (y % 16) // 4
    xo = (x + (row % 2) * 2) % 16
    if y % 4 == 3 or xo % 4 == 3:
        return C["dusk"]
    v = h(xo // 4, row, 21)
    c = C["ash"] if v > 0.66 else C["stone"] if v > 0.2 else C["fog"]
    if xo % 4 == 0 and y % 4 == 0:
        c = C["fog"] if c != C["fog"] else C["bone"]          # 왼쪽 위 빛
    return c


def tile(px):
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            g.set(x, y, px(x, y))
    return g


def plaza(x, y):          # 광장: 8×8 큰 돌판, 가운데 무늬
    if x % 8 == 7 or y % 8 == 7:
        return C["stone"]
    if x % 8 == 0 or y % 8 == 0:
        return C["bone"]
    return C["fog"] if h(x // 8, y // 8, 22) > 0.5 else C["cream"]


def planks(x, y):         # 나무 마루: 가로 널 4px, 엇갈린 이음매
    r = y // 4
    if y % 4 == 3:
        return C["bark"]
    if (x + r * 5) % 16 == 0:
        return C["bark"]
    return C["oak"] if y % 4 == 0 else (C["wood"] if h(x // 3, r, 23) > 0.15 else C["oak"])


def stone_floor(x, y):    # 실내 돌바닥: 8×8 판, 엇갈림
    xo = (x + (y // 8 % 2) * 4) % 16
    if y % 8 == 7 or xo % 8 == 7:
        return C["ink"]
    return C["stone"] if h(xo // 8, y // 8, 24) > 0.3 else C["dusk"]


def carpet(x, y):         # 붉은 카펫: 금색 테두리 무늬가 16 주기로 이어짐
    if y in (1, 14):
        return C["gold"]
    if y in (0, 15):
        return C["wine"]
    if (x + y) % 8 == 0 and 4 <= y <= 11:
        return C["coral"]
    return C["red"]


def plaster(x, y):        # 실내 벽: 회벽 위 + 나무 벽판 아래
    if y < 3:
        return C["oak"] if y < 2 else C["bark"]
    if y >= 11:
        return C["bark"] if y == 11 or x % 4 == 3 else C["wood"]
    return C["cream"] if h(x, y, 25) > 0.08 else C["bone"]


def wood_wall(x, y):      # 통나무 벽: 세로 통나무 4px
    if x % 4 == 3:
        return C["ink"]
    if x % 4 == 0:
        return C["oak"]
    return C["bark"] if (y + x // 4 * 5) % 11 == 0 else C["wood"]


def bridge(vertical):
    def px(x, y):
        a, b = (y, x) if vertical else (x, y)   # a: 다리 길이 방향, b: 폭 방향
        if b in (0, 15):
            return C["bark"]
        if b in (1, 14):
            return C["oak"]
        if a % 4 == 3:
            return C["bark"]
        return C["oak"] if a % 4 == 0 else C["wood"]
    return tile(px)


def fence(kind):
    g = Grid(16, 16)
    if kind in ("h", "post"):
        g.rect(0 if kind == "h" else 6, 6, 16 if kind == "h" else 4, 2, C["oak"])
        g.rect(0 if kind == "h" else 6, 10, 16 if kind == "h" else 4, 2, C["wood"])
    if kind == "v":
        g.rect(7, 0, 2, 16, C["wood"])
        g.rect(7, 0, 1, 16, C["oak"])
    if kind in ("h", "post", "v"):
        for px in ((6,) if kind != "h" else (2, 12)):
            g.rect(px, 3, 3, 11, C["wood"])
            g.rect(px, 3, 1, 11, C["oak"])
            g.rect(px, 3, 3, 1, C["straw"])
    return g.outline(C["bark"])


def tilled(x, y):         # 밭고랑: 가로 이랑
    r = y % 4
    if r == 0:
        return C["oak"]
    if r == 3:
        return C["bark"]
    return C["wood"] if h(x, y, 26) > 0.1 else C["oak"]


def hedge(x, y):          # 산울타리(사각으로 깎은 덤불, 위가 밝음)
    if y < 2:
        return C["lime"] if h(x, y, 27) > 0.4 else C["leaf"]
    if y > 13:
        return C["deep"]
    v = h(x, y, 28)
    return C["moss"] if v < 0.2 else C["sprout"] if v > 0.9 else C["leaf"]


def stairs(x, y):         # 돌계단 4단
    r = y % 4
    return C["bone"] if r == 0 else C["fog"] if r == 1 else C["stone"] if r == 2 else C["dusk"]


# ── 마을 배경 440×225 ──
SKIES = {
    "day": [(0, C["sky"]), (90, C["ice"]), (150, C["ice"])],
    "evening": [(0, C["plum"]), (60, C["violet"]), (110, C["coral"]), (150, C["amber"])],
    "night": [(0, C["ink"]), (70, C["plum"]), (150, C["navy"])],
}
# 시간대별 색: (먼 언덕, 가까운 언덕, 벽, 벽 그늘, 지붕, 지붕 그늘, 창, 땅 풀, 땅 길)
LOOK = {
    "day": (C["teal"], C["leaf"], C["cream"], C["bone"], C["red"], C["wine"], C["navy"], C["leaf"], C["wood"]),
    "evening": (C["violet"], C["moss"], C["clay"], C["oak"], C["wine"], C["plum"], C["gold"], C["moss"], C["oak"]),
    "night": (C["plum"], C["deep"], C["stone"], C["dusk"], C["dusk"], C["ink"], C["gold"], C["deep"], C["dusk"]),
}


def village(when):
    W, H, GROUND = 440, 225, 180
    far, near, wall, wall_d, roof, roof_d, win, grass, road = LOOK[when]
    g = Grid(W, H)
    stops = SKIES[when]
    for y in range(GROUND):
        for x in range(W):
            c = stops[-1][1]
            for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
                if y0 <= y < y1:
                    t = (y - y0) / (y1 - y0)
                    c = c1 if t * 16 > BAYER[y % 4][x % 4] else c0
            g.set(x, y, c)
    rnd = random.Random(11)
    if when == "night":
        for _ in range(140):
            g.set(rnd.randrange(W), rnd.randrange(110), rnd.choice([C["ash"], C["fog"], C["bone"]]))
        g.disc(70, 36, 12, C["fog"]); g.disc(68, 34, 10, C["bone"])
    elif when == "day":
        g.disc(370, 34, 13, C["cream"]); g.disc(370, 34, 10, C["gold"])
        for cx, cy in ((90, 40), (230, 26), (320, 70)):           # 구름
            for dx, r in ((-12, 7), (0, 10), (12, 7), (6, 6)):
                g.disc(cx + dx, cy, r, C["bone"] if dx else C["cream"])
            g.rect(cx - 18, cy + 4, 36, 4, C["bone"])
    else:
        g.disc(330, 132, 18, C["amber"]); g.disc(330, 132, 14, C["gold"])   # 지는 해
        for cx, cy in ((120, 60), (260, 44)):
            g.rect(cx - 26, cy, 52, 3, C["rose"]); g.rect(cx - 16, cy - 3, 32, 3, C["coral"])
    for x in range(W):                                            # 언덕 두 겹
        top = int(138 + 9 * math.sin(x / 41) + 4 * math.sin(x / 15 + 1))
        for y in range(top, GROUND):
            g.set(x, y, far)
        top2 = int(158 + 5 * math.sin(x / 29 + 2) + 3 * math.sin(x / 11))
        for y in range(top2, GROUND):
            g.set(x, y, near)

    def house(x, w, hgt, roof_h, chimney=False, sign=None):
        base = GROUND - 2
        top = base - hgt
        g.rect(x, top, w, hgt, wall)
        g.rect(x + w - 3, top, 3, hgt, wall_d)                     # 오른쪽 그늘
        for j in range(roof_h):                                   # 지붕 (삼각, 처마가 벽보다 넓음)
            half = (j + 1) * (w // 2 + 3) // roof_h
            g.rect(x + w // 2 - half, top - roof_h + j, 2 * half, 1, roof if j < roof_h - 1 else roof_d)
            g.set(x + w // 2 + half - 1, top - roof_h + j, roof_d)
        if chimney:
            g.rect(x + w - 10, top - roof_h + 2, 4, roof_h - 2, C["stone"])
            if when != "night":
                for k in range(3):
                    g.disc(x + w - 8 + k * 3, top - roof_h - 3 - k * 5, 2 + k * 0.5, C["fog"])
        g.rect(x + w // 2 - 3, base - 9, 6, 9, C["bark"])           # 문
        g.set(x + w // 2 + 1, base - 5, C["gold"])
        for wx in (x + 4, x + w - 10):                            # 창
            if wx + 6 < x + w // 2 - 3 or wx > x + w // 2 + 3:
                g.rect(wx, top + 5, 6, 5, C["ink"])
                lit = when != "day" and (wx + hgt) % 3 != 0
                g.rect(wx + 1, top + 6, 4, 3, win if lit or when == "day" else C["dusk"])
                if when == "day":
                    g.set(wx + 1, top + 6, C["sky"])
        if sign:
            g.rect(x + w // 2 + 5, base - 16, 6, 5, C["oak"]); g.rect(x + w // 2 + 6, base - 15, 4, 3, sign)

    for args in ((12, 34, 22, 14, True, None), (60, 44, 30, 18, False, C["red"]), (118, 30, 20, 12, True, None),
                 (262, 40, 28, 16, True, C["gold"]), (316, 52, 34, 20, False, C["teal"]), (382, 34, 22, 14, True, None)):
        house(*args)
    # 가운데 종탑 교회
    g.rect(168, 112, 26, 66, wall); g.rect(191, 112, 3, 66, wall_d)
    for j in range(22):
        half = (j + 1) * 15 // 22
        g.rect(181 - half, 90 + j, 2 * half, 1, roof)
    g.rect(196, 132, 50, 46, wall); g.rect(243, 132, 3, 46, wall_d)
    for j in range(14):
        half = (j + 1) * 28 // 14
        g.rect(221 - half, 118 + j, 2 * half, 1, roof if j < 13 else roof_d)
    g.disc(181, 124, 4, C["ink"]); g.disc(181, 124, 3, C["bone"] if when == "day" else win)   # 시계·창
    g.rect(214, 158, 14, 20, C["bark"]); g.disc(221, 158, 7, C["bark"])
    g.rect(180, 86, 2, 6, C["gold"]); g.rect(178, 88, 6, 2, C["gold"])
    for x in range(W):                                            # 땅: 풀 + 돌길 띠
        for y in range(GROUND - 2, H):
            if y < GROUND:
                c = grass
            elif 196 <= y < 214:
                c = cobble_px(x, y) if when == "day" else ([C["dusk"], C["stone"]][(cobble_px(x, y) in (C["fog"], C["bone"], C["ash"]))] if when == "evening" else
                                                         [C["ink"], C["dusk"]][(cobble_px(x, y) in (C["fog"], C["bone"]))])
            else:
                v = h(x, y, 30)
                c = road if 214 <= y < 216 else grass if v > 0.1 else (C["lime"] if when == "day" else C["moss"] if when == "evening" else C["teal"])
            g.set(x, y, c)
    for lx in (40, 150, 252, 362):                                # 가로등
        g.rect(lx, 168, 2, 28, C["ink"]); g.rect(lx - 2, 164, 6, 5, C["ink"])
        g.rect(lx - 1, 165, 4, 3, C["gold"] if when != "day" else C["fog"])
    return g


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name in TILES:
        terrain(name, cobble_px, grass_px, C["dusk"]).save(f"tiles/road/road_{name}.png")
    tile(cobble_px).save("tiles/road/cobble.png")
    for name, px in (("plaza", plaza), ("plank_floor", planks), ("stone_floor", stone_floor), ("carpet", carpet),
                     ("wall_plaster", plaster), ("wall_log", wood_wall), ("tilled_soil", tilled), ("hedge", hedge), ("stairs", stairs)):
        tile(px).save(f"tiles/town/{name}.png")
    bridge(False).save("tiles/town/bridge_h.png")
    bridge(True).save("tiles/town/bridge_v.png")
    fence("h").save("tiles/town/fence_h.png")
    fence("v").save("tiles/town/fence_v.png")
    fence("post").save("tiles/town/fence_post.png")
    for when in ("day", "evening", "night"):
        village(when).save(f"backgrounds/village/village_{when}.png")


if __name__ == "__main__":
    main()
