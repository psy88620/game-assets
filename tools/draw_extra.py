"""AI 없이 코드로 찍는 v1.7 보강: python tools/draw_extra.py

- effects/telegraph_circle·cone·line  공격 예고(바닥 위험 범위). 8프레임에 걸쳐 안쪽이 차오름 → 다 차면 공격
- effects/alert_mark                  머리 위 느낌표 4프레임(통통 튐)
- ui/font_crit·font_heal              치명타(금색)·회복(초록) 숫자 0~9 (ui/font와 같은 32px 칸)
- ui/words                            MISS·CRIT·BLOCK·HEAL·LEVEL UP 글자 그림
- effects/weather_*                   비·눈(이어 붙는 32px 타일 4프레임), 빗방울 튐·낙엽·꽃잎·반딧불 4프레임, 안개(64×32 타일)

반투명 픽셀 없이 체크무늬 디더로 흐린 느낌을 낸다. 색은 palette.hex 번호(draw.py의 C)만.
"""
import math
import sys

from draw import C, Grid
from draw_ui import GLYPHS

# ── 공격 예고 ──
def telegraph_circle(k, n=8):
    """빨간 테두리 원. 안쪽은 가운데부터 k/n 반지름까지 디더로 참."""
    g, c, r = Grid(64, 64), 32, 30
    fill = r * (k + 1) / n
    for y in range(64):
        for x in range(64):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            if r - 2 <= d <= r:
                g.set(x, y, C["red"] if d > r - 1 else C["coral"])
            elif d < fill and (x + y) % 2 == 0:
                g.set(x, y, C["red"] if d > fill - 2 else C["wine"])
    return g


def telegraph_cone(k, n=8, half=0.45):
    """왼쪽 가운데에서 오른쪽으로 퍼지는 부채꼴(±half 라디안). 안쪽은 뿌리부터 차오름."""
    g, ox, oy, r = Grid(64, 64), 2, 32, 60
    fill = r * (k + 1) / n
    for y in range(64):
        for x in range(64):
            dx, dy = x + 0.5 - ox, y + 0.5 - oy
            d, a = math.hypot(dx, dy), abs(math.atan2(dy, dx))
            if d > r or a > half:
                continue
            edge = d > r - 2 or a > half - 2.2 / max(d, 1)
            if edge:
                g.set(x, y, C["coral"])
            elif d < fill and (x + y) % 2 == 0:
                g.set(x, y, C["red"] if d > fill - 2 else C["wine"])
    return g


def telegraph_line(k, n=8):
    """가로 막대 64×16. 왼쪽부터 차오름(돌진·레이저 경로)."""
    g = Grid(64, 16)
    fill = 64 * (k + 1) / n
    for y in range(2, 14):
        for x in range(64):
            if y in (2, 13) or x in (0, 63):
                g.set(x, y, C["coral"])
            elif x < fill and (x + y) % 2 == 0:
                g.set(x, y, C["red"] if x > fill - 3 else C["wine"])
    return g


ALERT = ["0110", "0110", "0110", "0110", "0110", "0000", "0110", "0110"]


def alert_mark(f):
    g, k = Grid(32, 32), 2
    bob = [0, -2, -3, -2][f]
    ox, oy = 16 - 4, 8 + bob
    for j, row in enumerate(ALERT):
        for i, ch in enumerate(row):
            if ch == "1":
                g.rect(ox + i * k, oy + j * k, k, k, C["amber"] if j < 5 else C["gold"])
    return g.outline(C["red"]).outline()


# ── 글자 ──
LETTERS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def paint_rows(g, rows, ox, oy, k, face, shade):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "1":
                g.rect(ox + i * k, oy + j * k, k, k, face)
                if j + 1 == len(rows) or rows[j + 1][i] == "0":
                    g.rect(ox + i * k, oy + j * k + k - 1, k, 1, shade)


def digit(rows, face, shade, rim):
    g, k = Grid(32, 32), 3
    paint_rows(g, rows, (32 - 15) // 2, (32 - 21) // 2, k, face, shade)
    return g.outline(rim).outline()


def word(text, face, shade, rim, k=2):
    cols = [LETTERS[ch] for ch in text]
    w = sum(len(c[0]) for c in cols) * k + (len(cols) - 1) * k
    W = max(32, ((w + 8 + 15) // 16) * 16)
    g, x = Grid(W, 32), (W - w) // 2
    for c in cols:
        paint_rows(g, c, x, (32 - 7 * k) // 2, k, face, shade)
        x += len(c[0]) * k + k
    return g.outline(rim).outline()


# ── 날씨 ──
def rain(f):
    """이어 붙는 32px 타일. 비스듬한 빗줄기가 프레임마다 8px씩 내려감."""
    g = Grid(32, 32)
    for sx, sy, ln in ((3, 0, 5), (13, 9, 4), (22, 3, 6), (28, 19, 4), (8, 21, 5), (18, 26, 4)):
        for t in range(ln):
            x, y = (sx - t // 2) % 32, (sy + f * 8 + t) % 32
            g.set(x, y, C["ice"] if t == ln - 1 else C["sky"])
    return g


def snow(f):
    """이어 붙는 32px 타일. 눈송이가 내려가며 좌우로 흔들림."""
    g = Grid(32, 32)
    for i, (sx, sy, big) in enumerate(((4, 2, 1), (15, 11, 0), (25, 5, 1), (9, 20, 0), (21, 24, 1), (29, 16, 0))):
        x = (sx + round(math.sin((f + i) * math.pi / 2) * 1.5)) % 32
        y = (sy + f * 4) % 32
        g.set(x, y, C["bone"])
        if big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                g.set((x + dx) % 32, (y + dy) % 32, C["ice"])
    return g


def splash(f):
    g = Grid(16, 16)
    if f == 0:
        g.rect(7, 12, 2, 2, C["sky"])
    else:
        r = 1 + f * 1.6
        for a in range(0, 180, 30):
            x, y = 8 + math.cos(math.radians(a)) * r, 13 - math.sin(math.radians(a)) * r * 0.7
            g.set(int(x), int(y), C["ice"] if f < 3 else C["sky"])
    return g


def flutter(f, face, shade, petal=False):
    """빙글 도는 잎(f: 0~3 → 앞·옆·뒤·옆)."""
    g = Grid(16, 16)
    w = [5, 2, 4, 1][f]
    for j in range(-4, 5):
        hw = round(w * math.sqrt(max(0, 1 - (j / 4.5) ** 2)))
        for i in range(-hw, hw + 1):
            x, y = 8 + i + (j if not petal else j // 2) // 2, 8 + j
            g.set(x, y, shade if (i < 0) == (f < 2) else face)
    if not petal:
        g.set(8 + 5 // 2, 13, C["bark"])
    return g.outline()


def firefly(f):
    """가운데 밝은 점 + 디더 빛무리. 프레임마다 밝기가 숨쉬듯 바뀜."""
    g = Grid(16, 16)
    r = [2.5, 4, 5.5, 4][f]
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
            if d < r and (x + y) % 2 == 0:
                g.set(x, y, C["lime"] if d < r * 0.55 else C["leaf"])
    g.rect(7, 7, 2, 2, C["cream"] if f in (1, 2) else C["sprout"])
    return g


def fog(f):
    """64×32 가로로 이어지는 안개 띠. 띠 모양이 프레임마다 16px씩 흐름(4프레임 = 한 바퀴)."""
    g = Grid(64, 32)
    for y in range(32):
        for x in range(64):
            u = (x + f * 16) / 64 * 2 * math.pi
            band = 16 + 6 * math.sin(u) + 3 * math.sin(2 * u + 1)
            d = abs(y - band)
            if d < 4 and (x + y) % 2 == 0:
                g.set(x, y, C["fog"])
            elif d < 8 and (x % 2 == 0 and y % 2 == 0) and (x // 2 + y // 2) % 2 == 0:
                g.set(x, y, C["ash"])
    return g


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for k in range(8):
        telegraph_circle(k).save(f"effects/telegraph_circle/telegraph_circle_{k + 1}.png")
        telegraph_cone(k).save(f"effects/telegraph_cone/telegraph_cone_{k + 1}.png")
        telegraph_line(k).save(f"effects/telegraph_line/telegraph_line_{k + 1}.png")
    for f in range(4):
        alert_mark(f).save(f"effects/alert_mark/alert_mark_{f + 1}.png")
    for d in "0123456789":
        digit(GLYPHS[d], C["gold"], C["amber"], C["red"]).save(f"ui/font_crit/crit_{d}.png")
        digit(GLYPHS[d], C["lime"], C["leaf"], C["moss"]).save(f"ui/font_heal/heal_{d}.png")
    digit(GLYPHS["plus"], C["lime"], C["leaf"], C["moss"]).save("ui/font_heal/heal_plus.png")
    for text, face, shade, rim in (("MISS", C["fog"], C["ash"], C["stone"]), ("CRIT", C["gold"], C["amber"], C["red"]),
                                   ("BLOCK", C["ice"], C["sky"], C["navy"]), ("HEAL", C["lime"], C["leaf"], C["moss"]),
                                   ("LEVEL UP", C["cream"], C["gold"], C["amber"])):
        word(text, face, shade, rim).save(f"ui/words/{text.lower().replace(' ', '_')}.png")
    for f in range(4):
        rain(f).save(f"effects/weather_rain/weather_rain_{f + 1}.png")
        snow(f).save(f"effects/weather_snow/weather_snow_{f + 1}.png")
        splash(f).save(f"effects/weather_splash/weather_splash_{f + 1}.png")
        flutter(f, C["amber"], C["clay"]).save(f"effects/weather_leaf/weather_leaf_{f + 1}.png")
        flutter(f, C["rose"], C["skin"], petal=True).save(f"effects/weather_petal/weather_petal_{f + 1}.png")
        firefly(f).save(f"effects/weather_firefly/weather_firefly_{f + 1}.png")
        fog(f).save(f"effects/weather_fog/weather_fog_{f + 1}.png")


if __name__ == "__main__":
    main()
