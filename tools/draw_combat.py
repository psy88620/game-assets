"""AI 없이 코드로 찍는 전투·던전 보강: 동굴 오토타일, 용암·독 늪, 던전 소품 타일, 그림자·바닥 흔적,
보스 체력바·쿨다운 덮개, 대화창·말풍선, 숲·동굴 시차 배경(3겹). 다시 만들기: python tools/draw_combat.py
"""
import math
import random
import sys

from draw import BAYER, C, Grid, floor, h, with_object
from draw_ui import TILES, terrain


# ── 동굴 오토타일 16px: 안쪽은 동굴 바닥, 바깥은 바위 ──
def cave_px(x, y):
    v = h(x, y, 21)
    return C["stone"] if v < 0.1 else C["ink"] if v > 0.93 else C["dusk"]


def rock_px(x, y):
    v = h(x, y, 22)
    return C["dusk"] if v < 0.15 else C["ash"] if v > 0.95 else C["ink"]


# ── 흐르는 바닥 4프레임 ──
def flow(f, base, crest, glint):
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            wave = (y + round(1.4 * math.sin((x + f * 4) * 2 * math.pi / 16))) % 8
            c = crest if wave == 0 else base
            if wave in (0, 1) and ((x + f * 4) * 5 + y) % 16 < 2:
                c = glint
            g.set(x, y, c)
    return g


def bubbles(g, f, c):
    """독 늪 거품: 프레임마다 자리를 옮기며 부풀었다 터짐."""
    for i, (bx, by) in enumerate(((4, 4), (11, 9), (6, 12))):
        r = (f + i) % 4
        if r == 1:
            g.set(bx, by, c)
        elif r == 2:
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                g.set(bx + dx, by + dy, c)
    return g


# ── 던전 소품 타일 ──
def stairs(down):
    g = Grid(16, 16)
    for y in range(16):
        step = y // 4
        for x in range(16):
            edge = y % 4 == 0
            c = (C["ash"] if edge else C["stone"]) if not down else (C["stone"] if edge else C["dusk"])
            if down and step >= 2:
                c = C["dusk"] if edge else C["ink"]   # 아래로 갈수록 어둡게
            if not down and step <= 1:
                c = C["fog"] if edge else C["ash"]
            if x in (0, 15):
                c = C["ink"]
            g.set(x, y, c)
    return g


def trap_plate():
    def draw(o):
        o.rect(3, 3, 10, 10, C["stone"])
        o.rect(3, 3, 10, 1, C["ash"]); o.rect(3, 3, 1, 10, C["ash"])
        o.rect(5, 5, 6, 6, C["dusk"])
        for i in range(5, 11, 2):
            o.set(i, 7, C["ash"]); o.set(i + 1, 9, C["ash"])
    return with_object(floor(), draw)


def pit():
    g = floor()
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d < 6:
                g.set(x, y, C["ink"])
            elif d < 7 and y < 8:
                g.set(x, y, C["dusk"])
    return g


def cracked_floor():
    g = floor()
    x = 3
    for y in range(2, 15):
        g.set(x, y, C["ink"])
        if h(x, y, 31) < 0.4:
            x += 1
            g.set(x, y, C["ink"])
        if y == 8:
            for i in range(1, 5):
                g.set(x + i, y + i // 2, C["ink"])
    return g


def moss_floor():
    g = floor()
    for y in range(16):
        for x in range(16):
            if g.get(x, y) != C["ink"] and h(x, y, 33) < 0.28 + 0.2 * math.sin(x / 3) * math.sin(y / 4):
                g.set(x, y, C["moss"] if h(x, y, 34) < 0.7 else C["leaf"])
    return g


def bones_floor():
    def draw(o):
        o.rect(3, 9, 7, 1, C["bone"]); o.set(2, 8, C["bone"]); o.set(2, 10, C["bone"]); o.set(10, 8, C["bone"]); o.set(10, 10, C["bone"])
        o.disc(11.5, 5.5, 2.4, C["bone"]); o.set(11, 5, C["ink"]); o.set(13, 5, C["ink"]); o.rect(11, 7, 2, 1, C["fog"])
    return with_object(floor(), draw)


# ── 그림자·바닥 흔적 32px (투명은 0 아니면 255라 그림자는 바둑판 디더) ──
def shadow(rx, ry):
    g = Grid(32, 32)
    for y in range(32):
        for x in range(32):
            d = ((x + 0.5 - 16) / rx) ** 2 + ((y + 0.5 - 26) / ry) ** 2
            if d <= 1 and (d < 0.55 or (x + y) % 2 == 0):
                g.set(x, y, C["ink"])
    return g


def splat(seed, cols, r0, spikes):
    """가운데서 들쭉날쭉 번진 얼룩. cols는 안쪽→바깥 색."""
    rnd = random.Random(seed)
    lobes = [rnd.uniform(0.7, 1.15) for _ in range(spikes)]
    g = Grid(32, 32)
    for y in range(32):
        for x in range(32):
            dx, dy = x + 0.5 - 16, (y + 0.5 - 18) * 1.5
            a = (math.atan2(dy, dx) / (2 * math.pi)) % 1 * spikes
            i = int(a)
            k = lobes[i] + (lobes[(i + 1) % spikes] - lobes[i]) * (a - i)
            t = math.hypot(dx, dy) / (r0 * k)
            if t <= 1:
                g.set(x, y, cols[min(len(cols) - 1, int(t * len(cols)))])
    for _ in range(5):                         # 튄 방울
        a, d = rnd.uniform(0, 2 * math.pi), r0 * rnd.uniform(1.15, 1.4)
        g.set(round(16 + math.cos(a) * d), round(18 + math.sin(a) * d / 1.5), cols[-1])
    return g


def crack_decal():
    g = Grid(32, 32)
    rnd = random.Random(5)
    for a in range(6):
        ang = a * math.pi / 3 + rnd.uniform(-0.3, 0.3)
        x, y = 16.0, 18.0
        for s in range(rnd.randint(7, 11)):
            ang += rnd.uniform(-0.4, 0.4)
            x += math.cos(ang); y += math.sin(ang) / 1.5
            g.set(round(x), round(y), C["ink"])
    g.disc(16, 18, 2, C["ink"])
    return g


def puddle(cols, seed):
    g = splat(seed, cols, 10, 5)
    for y in range(32):                        # 위쪽 반짝임
        for x in range(32):
            if g.get(x, y) is not None and g.get(x, y - 1) is None and h(x, y, seed) < 0.5:
                g.set(x, y + 1, C["ice"])
    return g


# ── 보스 체력바(좌·가운데·우 + 채움)·쿨다운 덮개 32px ──
def boss_bar(part):
    g = Grid(32, 32)
    if part == "fill":
        g.rect(0, 12, 32, 8, C["red"]); g.rect(0, 13, 32, 2, C["coral"]); g.rect(0, 18, 32, 2, C["wine"])
        return g
    g.rect(0, 9, 32, 14, C["ink"]); g.rect(0, 10, 32, 1, C["gold"]); g.rect(0, 21, 32, 1, C["amber"])
    g.rect(0, 12, 32, 8, C["dusk"])
    if part == "left":
        g.rect(0, 6, 10, 20, C["ink"])
        for y in range(7, 25):                 # 해골 방패
            w = 4 if y < 20 else 4 - (y - 19)
            g.rect(5 - w, y, 2 * w, 1, C["gold"] if y in (7, 24) else C["amber"])
        g.disc(5, 14, 3, C["bone"]); g.set(4, 14, C["ink"]); g.set(6, 14, C["ink"]); g.rect(4, 17, 3, 1, C["fog"])
    if part == "right":
        g.rect(28, 7, 4, 18, C["ink"]); g.rect(29, 8, 2, 16, C["amber"]); g.rect(29, 8, 1, 16, C["gold"])
    return g


def cooldown(k, n=8):
    """남은 시간 (n - k)/n 만큼 시계 방향으로 덮는 어두운 디더."""
    g = Grid(32, 32)
    left = (n - k) / n
    for y in range(32):
        for x in range(32):
            a = (math.atan2(x + 0.5 - 16, -(y + 0.5 - 16)) / (2 * math.pi)) % 1
            if a >= 1 - left and (x + y) % 2 == 0:
                g.set(x, y, C["ink"])
    for y in range(32):
        for x in range(32):
            if x in (0, 31) or y in (0, 31):
                g.set(x, y, C["fog"] if k == n else C["ink"])
    return g


# ── 시차 배경 440×225: far(불투명)·mid·near(투명 위쪽) ──
W, H = 440, 225


def sky(g, stops):
    for y in range(H):
        for x in range(W):
            c = stops[-1][1]
            for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
                if y0 <= y < y1:
                    c = c1 if (y - y0) / (y1 - y0) * 16 > BAYER[y % 4][x % 4] else c0
            g.set(x, y, c)


def ridge(g, base, amp, f1, f2, c, seed=0):
    for x in range(W):
        top = int(base + amp * math.sin(x / f1 + seed) + amp * 0.5 * math.sin(x / f2 + seed * 2))
        for y in range(top, H):
            g.set(x, y, c)


def tree(g, x, ground, hgt, leaf, dark, trunk):
    g.rect(x - 1, ground - hgt // 3, 3, hgt // 3, trunk)
    for i in range(3):
        cy, r = ground - hgt // 3 - i * hgt // 5, hgt // 3 - i * hgt // 10
        g.disc(x + 0.5, cy, r, dark)
        g.disc(x - 0.5, cy - 1, r - 1.5, leaf)


def forest(layer):
    g = Grid(W, H)
    rnd = random.Random(11)
    if layer == "far":
        sky(g, [(0, C["sky"]), (120, C["ice"]), (200, C["cream"])])
        g.disc(80, 50, 14, C["cream"])
        ridge(g, 120, 10, 40, 17, C["teal"], seed=1)
        ridge(g, 150, 6, 23, 11, C["deep"], seed=2)
        return g
    if layer == "mid":
        for x in range(-10, W + 10, 22):
            tree(g, x + rnd.randint(-5, 5), 190, rnd.randint(60, 80), C["moss"], C["deep"], C["bark"])
        g.rect(0, 186, W, H - 186, C["moss"])
        return g
    for tx, tw in ((30, 18), (170, 12), (330, 22)):   # near: 굵기가 다른 앞 나무줄기, 뿌리
        g.rect(tx, 0, tw, 205, C["bark"]); g.rect(tx + 2, 0, 3, 205, C["wood"]); g.rect(tx + tw - 3, 0, 3, 205, C["ink"])
        for k in range(8):
            g.rect(tx - k, 197 + k, tw + 2 * k, 1, C["bark"])
    for x in range(W):                         # 위쪽 잎 덮개
        bot = int(22 + 8 * math.sin(x / 11) + 5 * math.sin(x / 4.3 + 2))
        for y in range(bot):
            g.set(x, y, C["deep"] if y < bot - 3 else C["moss"] if (x + y) % 3 else C["leaf"])
    for x in range(W):
        top = int(200 + 5 * math.sin(x / 7) + 3 * math.sin(x / 3.1))
        for y in range(top, H):
            g.set(x, y, C["leaf"] if y == top else C["moss"] if (x + y) % 5 else C["deep"])
    return g


def cave(layer):
    g = Grid(W, H)
    rnd = random.Random(13)
    if layer == "far":
        sky(g, [(0, C["ink"]), (110, C["dusk"]), (225, C["plum"])])
        for _ in range(60):                    # 빛나는 수정 점
            g.set(rnd.randrange(W), rnd.randrange(40, 200), rnd.choice([C["teal"], C["violet"], C["lilac"]]))
        ridge(g, 165, 12, 30, 9, C["plum"], seed=3)
        return g
    if layer == "mid":
        for x in range(0, W, 34):              # 종유석·석순
            sx, ln = x + rnd.randint(0, 20), rnd.randint(30, 70)
            for y in range(ln):
                w = max(1, int(6 * (1 - y / ln)))
                g.rect(sx - w, y, 2 * w, 1, C["dusk"] if y % 9 else C["stone"])
            bx, bh = x + rnd.randint(0, 25), rnd.randint(20, 45)
            for y in range(bh):
                w = max(1, int(7 * (y / bh)))
                g.rect(bx - w, 200 - bh + y, 2 * w, 1, C["dusk"])
        for i in range(5):                     # 수정 무리
            cx = 40 + i * 90 + rnd.randint(-10, 10)
            for j, (dx, hh) in enumerate(((-4, 10), (0, 16), (4, 8))):
                for y in range(hh):
                    w = 2 if y > 2 else 1
                    g.rect(cx + dx - w // 2, 200 - y, w, 1, C["violet"] if (j + y) % 4 else C["lilac"])
        g.rect(0, 200, W, H - 200, C["dusk"])
        return g
    for x in range(W):                         # near: 앞쪽 바위 테두리
        top = int(208 + 8 * math.sin(x / 19) + 4 * math.sin(x / 6))
        for y in range(top, H):
            g.set(x, y, C["stone"] if y == top else C["ink"] if h(x, y, 40) < 0.3 else C["dusk"])
        bot = int(14 + 10 * math.sin(x / 23 + 1) + 5 * math.sin(x / 7))
        for y in range(0, bot):
            g.set(x, y, C["ink"] if y < bot - 1 else C["dusk"])
    return g


# ── 대화창 32px 9분할(테두리 8px) + 말풍선 + 다음 화살표 ──
def dialog_box(face, rim, light):
    g = Grid(32, 32)
    g.rect(0, 0, 32, 32, C["ink"])
    g.rect(1, 1, 30, 30, face)
    for k, c in ((2, rim), (3, C["ink"]), (5, light)):   # 겹 테두리: 바깥 띠 · 검은 홈 · 안쪽 가는 선
        g.rect(k, k, 32 - 2 * k, 1, c); g.rect(k, 31 - k, 32 - 2 * k, 1, c)
        g.rect(k, k, 1, 32 - 2 * k, c); g.rect(31 - k, k, 1, 32 - 2 * k, c)
    for cx, cy in ((0, 0), (31, 0), (0, 31), (31, 31)):   # 바깥 모서리 둥글게
        g.set(cx, cy, None)
    return g


def portrait_frame():
    """가운데가 빈 초상화 틀(테두리 4px). 늘려서 64px 초상화를 감싼다."""
    g = Grid(32, 32)
    for k, c in ((0, C["ink"]), (1, C["gold"]), (2, C["amber"]), (3, C["ink"])):
        g.rect(k, k, 32 - 2 * k, 1, c); g.rect(k, 31 - k, 32 - 2 * k, 1, c)
        g.rect(k, k, 1, 32 - 2 * k, c); g.rect(31 - k, k, 1, 32 - 2 * k, c)
    g.rect(1, 1, 30, 1, C["cream"]); g.rect(1, 1, 1, 30, C["cream"])
    return g


def bubble():
    g = Grid(32, 32)
    g.rect(2, 0, 28, 32, C["bone"]); g.rect(0, 2, 32, 28, C["bone"]); g.rect(1, 1, 30, 30, C["bone"])
    g.rect(1, 29, 30, 1, C["fog"]); g.rect(2, 30, 28, 1, C["fog"])   # 아래 그늘
    edge = [(x, y) for y in range(32) for x in range(32) if g.get(x, y) is not None and any(
        g.get(x + dx, y + dy) is None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in edge + [(x, y) for x in (0, 31) for y in (0, 31)]:
        g.set(x, y, C["ink"]) if g.get(x, y) is not None else None
    return g


def bubble_tail(think):
    """말풍선 아래에 붙이는 꼬리(윗변이 말풍선 밑변에 겹침). think면 작은 동그라미 셋"""
    g = Grid(32, 32)
    if think:
        for cx, cy, r in ((15, 4, 3.2), (12, 11, 2.2), (10, 16, 1.4)):
            g.disc(cx, cy, r, C["bone"])
        return g.outline()
    for y in range(12):
        w = max(1, 8 - y * 2 // 3)
        g.rect(12 - y // 3, y, w, 1, C["bone"])
    g.outline()
    g.rect(10, 0, 12, 1, C["bone"])   # 윗줄은 말풍선과 이어지게 테두리 없이
    return g


def next_arrow(f):
    g = Grid(32, 32)
    oy = 11 + (0, 1, 2, 1)[f]
    for j in range(5):
        g.rect(12 + j, oy + j, 9 - 2 * j, 1, C["gold"] if j else C["cream"])
    return g.outline()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name in TILES:
        terrain(name, cave_px, rock_px, C["ash"]).save(f"tiles/cave/cave_{name}.png")
    for f in range(4):
        flow(f, C["red"], C["amber"], C["gold"]).save(f"tiles/lava_anim/lava_anim_{f + 1}.png")
        bubbles(flow(f, C["moss"], C["leaf"], C["lime"]), f, C["sprout"]).save(f"tiles/poison_anim/poison_anim_{f + 1}.png")
    for name, g in (("stairs_down", stairs(True)), ("stairs_up", stairs(False)), ("trap_plate", trap_plate()), ("pit", pit()),
                    ("cracked_floor", cracked_floor()), ("moss_floor", moss_floor()), ("bones", bones_floor())):
        g.save(f"tiles/dungeon/{name}.png")
    for name, (rx, ry) in (("shadow_small", (6, 2.5)), ("shadow_medium", (10, 3.5)), ("shadow_large", (15, 5))):
        shadow(rx, ry).save(f"objects/decals/{name}.png")
    splat(1, [C["ink"], C["dusk"], C["stone"]], 11, 9).save("objects/decals/scorch.png")
    crack_decal().save("objects/decals/crack.png")
    splat(2, [C["lime"], C["sprout"], C["leaf"]], 9, 7).save("objects/decals/goo.png")
    puddle([C["blue"], C["sky"]], 3).save("objects/decals/puddle.png")
    splat(4, [C["ice"], C["sky"], C["blue"]], 10, 6).save("objects/decals/frost.png")
    for part in ("left", "mid", "right", "fill"):
        boss_bar(part).save(f"ui/boss_bar/boss_bar_{part}.png")
    for k in range(8):
        cooldown(k).save(f"ui/cooldown/cooldown_{k + 1}.png")
    dialog_box(C["navy"], C["sky"], C["deep"]).save("ui/dialog/dialog_box.png")
    dialog_box(C["wood"], C["straw"], C["oak"]).save("ui/dialog/name_plate.png")
    portrait_frame().save("ui/dialog/portrait_frame.png")
    bubble().save("ui/dialog/bubble.png")
    bubble_tail(False).save("ui/dialog/bubble_tail.png")
    bubble_tail(True).save("ui/dialog/bubble_think.png")
    for f in range(4):
        next_arrow(f).save(f"ui/dialog/next_arrow_{f + 1}.png")
    for layer in ("far", "mid", "near"):
        forest(layer).save(f"backgrounds/forest/forest_{layer}.png")
        cave(layer).save(f"backgrounds/cave/cave_{layer}.png")


if __name__ == "__main__":
    main()
