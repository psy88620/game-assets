"""AI 없이 코드로 찍는 UI·지형: python tools/draw_ui.py

- ui/windows   창 9분할(32px, 테두리 8px): 나무·돌·양피지
- ui/buttons   버튼 9분할(32px, 테두리 6px): 보통·올림·누름·끔
- ui/bars      막대(테두리 + 채움 4색 + 빈칸). 같은 자리에 겹쳐 그리면 됨, 가로로 늘릴 땐 양끝 4px 고정
- ui/font      숫자 글꼴 0~9와 + - % / x : (32px 칸 가운데, 흰 글자 + 검은 테두리)
- tiles/grass  풀·흙 오토타일 13장 + 풀·흙 바탕 (16px)
- tiles/shore  물가 오토타일 13장 (물 안쪽, 풀 바깥) (16px)
- tiles/water_anim  출렁이는 물 4프레임 (16px, 이어 붙여도 이음새 맞음)

모든 색은 palette.hex 번호(draw.py의 C)만 쓴다.
"""
import math
import sys

from draw import C, Grid, h

# ── 글꼴: 5×7 숫자·기호 ──
GLYPHS = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "plus": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "minus": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "percent": ["11001", "11001", "00010", "00100", "01000", "10011", "10011"],
    "slash": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "x": ["00000", "10001", "01010", "00100", "01010", "10001", "00000"],
    "colon": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
}


def glyph(rows, k=3):
    g = Grid(32, 32)
    w, hh = len(rows[0]) * k, len(rows) * k
    ox, oy = (32 - w) // 2, (32 - hh) // 2
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "1":
                g.rect(ox + i * k, oy + j * k, k, k, C["bone"])
                if j + 1 == len(rows) or rows[j + 1][i] == "0":   # 획 아래쪽 끝만 그늘
                    g.rect(ox + i * k, oy + j * k + k - 1, k, 1, C["fog"])
    return g.outline().outline(C["ink"])


# ── 창·버튼 9분할 ──
def window(face, rim, light, dark, corner):
    g = Grid(32, 32)
    g.rect(0, 0, 32, 32, C["ink"])
    g.rect(1, 1, 30, 30, rim)
    g.rect(1, 1, 30, 1, light)
    g.rect(1, 1, 1, 30, light)
    g.rect(1, 30, 30, 1, dark)
    g.rect(30, 1, 1, 30, dark)
    g.rect(4, 4, 24, 24, C["ink"])
    g.rect(5, 5, 22, 22, face)
    for y in range(5, 27):
        for x in range(5, 27):
            if h(x, y, 7) < 0.07:
                g.set(x, y, dark if face != dark else C["ink"])
    g.rect(5, 5, 22, 1, dark)            # 안쪽 위 그늘
    for cx, cy in ((2, 2), (27, 2), (2, 27), (27, 27)):   # 모서리 장식(금속 징)
        g.rect(cx, cy, 3, 3, corner)
        g.set(cx, cy, C["cream"])
    return g


def button(state):
    face, light, dark = {"normal": ("blue", "sky", "navy"), "hover": ("sky", "ice", "blue"),
                         "pressed": ("navy", "blue", "ink"), "disabled": ("stone", "ash", "dusk")}[state]
    g = Grid(32, 32)
    top = 2 if state == "pressed" else 0
    g.rect(0, top, 32, 32 - top, C["ink"])
    g.rect(1, top + 1, 30, 30 - top, C[face])
    if state != "pressed":
        g.rect(1, 26, 30, 5, C[dark])       # 두께(아래)
        g.rect(1, 26, 30, 1, C["ink"])
    g.rect(2, top + 1, 28, 1, C[light])
    g.rect(1, top + 2, 1, 22 - top if state != "pressed" else 28, C[light])
    return g


def bar(kind):
    g = Grid(32, 32)
    if kind == "frame":
        g.rect(0, 10, 32, 12, C["ink"])
        g.rect(1, 11, 30, 10, C["ash"])
        g.rect(1, 11, 30, 1, C["fog"])
        g.rect(2, 12, 28, 8, C["ink"])
        return g
    if kind == "empty":
        g.rect(2, 12, 28, 8, C["dusk"])
        g.rect(2, 12, 28, 1, C["ink"])
        return g
    base, light, dark = {"red": ("red", "coral", "wine"), "blue": ("blue", "sky", "navy"),
                         "green": ("leaf", "lime", "moss"), "gold": ("gold", "cream", "amber")}[kind]
    g.rect(2, 12, 28, 8, C[base])
    g.rect(2, 13, 28, 2, C[light])
    g.rect(2, 18, 28, 2, C[dark])
    g.rect(3, 13, 6, 1, C["cream"])        # 반짝임
    return g


# ── 지형 오토타일 16px ──
# 바깥 모서리 이름: 안쪽 영역에서 본 바깥쪽 방향. in_은 안쪽으로 파인 모서리
TILES = ["nw", "n", "ne", "w", "c", "e", "sw", "s", "se", "in_nw", "in_ne", "in_sw", "in_se"]


def inside(name, x, y):
    """(x, y) 픽셀이 안쪽 영역(풀·물)인가. 경계는 가장자리에서 5px 안, 모서리는 둥글게."""
    t, r = 5, 4
    wob = lambda v: 1 if math.sin(v * 2 * math.pi / 16 * 2) > 0.55 else 0   # 16 주기 출렁임
    if name == "c":
        return True
    if name.startswith("in_"):
        d = name[3:]
        cx = 16 if "e" in d else -1
        cy = -1 if "n" in d else 16
        return (x - cx) ** 2 + (y - cy) ** 2 > (t + 1) ** 2
    n, s, e, w = "n" in name, "s" in name, "e" in name, "w" in name
    if n and y < t - wob(x):
        return False
    if s and y > 15 - t + wob(x):
        return False
    if w and x < t - wob(y):
        return False
    if e and x > 15 - t + wob(y):
        return False
    if (n or s) and (e or w):   # 바깥 모서리 둥글게
        ccx = 15 - t - r + 0.5 if e else t + r - 0.5
        ccy = t + r - 0.5 if n else 15 - t - r + 0.5
        if (x > ccx if e else x < ccx) and (y < ccy if n else y > ccy):
            return (x - ccx) ** 2 + (y - ccy) ** 2 <= r * r
    return True


def grass_px(x, y):
    v = h(x, y, 11)
    return C["lime"] if v < 0.1 else C["moss"] if v > 0.92 else C["sprout"] if v < 0.13 else C["leaf"]


def dirt_px(x, y):
    v = h(x, y, 12)
    return C["oak"] if v < 0.12 else C["bark"] if v > 0.9 else C["wood"]


def water_px(x, y, f=0):
    wave = (y + round(1.4 * math.sin((x + f * 4) * 2 * math.pi / 16))) % 8
    c = C["blue"] if wave == 0 else C["navy"]
    if wave == 0 and ((x + f * 4) * 5 + y) % 16 < 3:
        c = C["sky"]
    return c


def terrain(name, in_px, out_px, edge):
    g = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            g.set(x, y, in_px(x, y) if inside(name, x, y) else out_px(x, y))
    # 경계: 안쪽 가장자리 한 줄을 edge 색으로
    for y in range(16):
        for x in range(16):
            if inside(name, x, y) and any(not inside(name, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                          if 0 <= x + dx < 16 and 0 <= y + dy < 16):
                g.set(x, y, edge)
    return g


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    window(C["wood"], C["oak"], C["straw"], C["bark"], C["gold"]).save("ui/windows/panel_wood.png")
    window(C["dusk"], C["stone"], C["ash"], C["ink"], C["fog"]).save("ui/windows/panel_stone.png")
    window(C["cream"], C["straw"], C["cream"], C["oak"], C["wood"]).save("ui/windows/panel_parchment.png")
    for s in ("normal", "hover", "pressed", "disabled"):
        button(s).save(f"ui/buttons/button_{s}.png")
    for k in ("frame", "empty", "red", "blue", "green", "gold"):
        bar(k).save(f"ui/bars/bar_{k}.png")
    for k, rows in GLYPHS.items():
        glyph(rows).save(f"ui/font/digit_{k}.png")
    for name in TILES:
        terrain(name, grass_px, dirt_px, C["moss"]).save(f"tiles/grass/grass_{name}.png")
        terrain(name, water_px, grass_px, C["ice"]).save(f"tiles/shore/shore_{name}.png")
    terrain("c", dirt_px, dirt_px, C["wood"]).save("tiles/grass/dirt.png")
    for f in range(4):
        g = Grid(16, 16)
        for y in range(16):
            for x in range(16):
                g.set(x, y, water_px(x, y, f))
        g.save(f"tiles/water_anim/water_anim_{f + 1}.png")


if __name__ == "__main__":
    main()
