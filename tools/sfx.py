"""코드로 합성하는 효과음(CC0, 녹음 없음): python tools/sfx.py → sounds/*.wav (44.1kHz mono 16bit)

같은 씨앗으로 늘 같은 소리가 나온다. 소리마다 아래 SOUNDS의 함수 하나.
"""
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def t(dur):
    return np.arange(int(SR * dur)) / SR


def env(n, attack=0.002, decay=0.2):
    x = np.arange(n) / SR
    return np.minimum(1, x / attack) * np.exp(-x / decay)


def noise(dur):
    return rng.uniform(-1, 1, int(SR * dur))


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def low(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def high(x, f):
    return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)


def sweep(f0, f1, dur):
    f = np.geomspace(f0, f1, int(SR * dur))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[: len(p)] += p
    return out


def at(x, sec):
    return np.concatenate([np.zeros(int(SR * sec)), x])


def thud(f0=120, f1=45, dur=0.25, vol=1.0):
    return sweep(f0, f1, dur) * env(int(SR * dur), 0.001, dur / 4) * vol


def ping(f, dur, decay, vol, square=False):
    s = np.sin(2 * np.pi * f * t(dur))
    return (np.sign(s) if square else s) * env(int(SR * dur), 0.001, decay) * vol


def creak(dur, f0, f1):
    """나무 삐걱: 초당 f0→f1번 붙었다 미끄러지는 마찰 펄스에 나무 공명(세 대역)을 입힘"""
    n = int(SR * dur)
    wobble = 1 + 0.25 * low(rng.standard_normal(n), 8) / 0.05   # 손이 고르지 않게 미는 느낌
    phase = np.cumsum(np.geomspace(f0, f1, n) * np.clip(wobble, 0.4, 1.8)) / SR
    pulses = (np.diff(np.floor(phase), prepend=0) > 0).astype(float)
    body = sum(band(pulses, fc * 0.92, fc * 1.08) * g for fc, g in ((540, 1), (1180, 0.7), (2350, 0.4)))
    body /= np.abs(body).max()
    return body * np.sin(np.pi * np.arange(n) / n) ** 0.6


# ── 소리들 ──
def hit():
    return mix(band(noise(0.12), 1500, 5000) * env(int(SR * 0.12), 0.001, 0.025), thud(160, 60, 0.15, 0.9))


def hit_heavy():
    return mix(band(noise(0.2), 600, 3000) * env(int(SR * 0.2), 0.001, 0.05), thud(110, 35, 0.4, 1.2))


def crit():
    ring = sum(ping(f, 0.5, 0.12, a) for f, a in ((1870, 0.25), (2630, 0.15), (3410, 0.1)))
    return mix(hit_heavy(), ring)


def slash():
    n = noise(0.22)
    step_ = 441
    sw = np.concatenate([band(n[i:i + step_], 800 + i / len(n) * 4000, 1600 + i / len(n) * 7000) for i in range(0, len(n), step_)])
    return sw * np.sin(np.pi * np.arange(len(sw)) / len(sw)) ** 2 * 1.5


def arrow_shoot():
    return mix(ping(220, 0.25, 0.05, 0.7), at(high(noise(0.18), 3000) * np.hanning(int(SR * 0.18)) * 0.5, 0.02))


def arrow_hit():
    return mix(band(noise(0.08), 2000, 6000) * env(int(SR * 0.08), 0.001, 0.015), thud(300, 120, 0.08, 0.6))


def magic_cast():
    x = t(0.6)
    shimmer = sum(np.sin(2 * np.pi * f * x + 3 * np.sin(2 * np.pi * 6 * x)) for f in (880, 1320, 1760)) / 3
    return mix(shimmer * env(len(x), 0.08, 0.2), sweep(400, 1600, 0.6) * env(len(x), 0.05, 0.15) * 0.4)


def magic_hit():
    return mix(sweep(2400, 600, 0.3) * env(int(SR * 0.3), 0.001, 0.08) * 0.6, band(noise(0.25), 3000, 9000) * env(int(SR * 0.25), 0.001, 0.06))


def fireball():
    n = int(SR * 0.7)
    roar = low(noise(0.7), 900) * np.hanning(n) * 2.5
    crackle = (rng.random(n) > 0.997) * rng.uniform(-1, 1, n) * np.hanning(n)
    return mix(roar, crackle * 0.8)


def explosion():
    boom = low(noise(1.2), 400) * env(int(SR * 1.2), 0.002, 0.35) * 3
    return mix(boom, thud(80, 28, 0.8, 1.4), band(noise(0.15), 1000, 6000) * env(int(SR * 0.15), 0.001, 0.03))


def boss_roar():
    """포효: 거친 숨(잡음)을 '아—' 모음 대역(400→800→500Hz)으로 걸러 30Hz로 떨게 하고 낮은 몸통 울림을 깖"""
    d, hop = 1.4, 441
    n = noise(d)
    centers = np.interp(np.arange(0, len(n), hop), [0, len(n) * 0.3, len(n)], [400, 800, 500])
    voice = np.concatenate([band(n[i:i + hop], c * 0.6, c * 1.6) for i, c in zip(range(0, len(n), hop), centers)])
    x = t(d)
    rough = 1 + 0.6 * np.sin(2 * np.pi * 31 * x) * np.sin(2 * np.pi * 7 * x)
    sub = sweep(75, 52, d) * 0.5
    shape = np.minimum(1, x / 0.12) * np.exp(-np.maximum(0, x - 0.7) / 0.3)
    return (low(voice * rough, 2500) * 3 + sub) * shape


def break_wood():
    cracks = mix(*[at(band(noise(0.06), 400, 3000) * env(int(SR * 0.06), 0.001, 0.012), k * 0.035 + rng.uniform(0, 0.02)) for k in range(6)])
    return mix(thud(180, 70, 0.2, 0.8), cracks * 1.5)


def break_pot():
    shards = mix(*[at(ping(rng.uniform(2000, 5000), 0.12, 0.03, 0.4), rng.uniform(0, 0.25)) for _ in range(10)])
    return mix(band(noise(0.1), 800, 4000) * env(int(SR * 0.1), 0.001, 0.02), shards, thud(240, 120, 0.1, 0.5))


def break_crystal():
    tings = mix(*[at(ping(f, 0.6, 0.18, 0.35), k * 0.04) for k, f in enumerate((2093, 2637, 3136, 3951, 4699))])
    return mix(tings, high(noise(0.1), 5000) * env(int(SR * 0.1), 0.001, 0.02))


def door_open():
    return mix(creak(0.7, 90, 160) * 0.8, at(thud(140, 60, 0.2, 0.6), 0.65))


def door_locked():
    rattle = band(noise(0.05), 1500, 5000) * env(int(SR * 0.05), 0.001, 0.01) + thud(400, 250, 0.05, 0.3)
    return mix(*[at(rattle, k * 0.09) for k in range(3)])


def unlock():
    def click(f):
        return band(noise(0.04), f, f * 2.5) * env(int(SR * 0.04), 0.001, 0.006) * 2
    return mix(click(2500), at(click(1500), 0.12), at(thud(500, 300, 0.06, 0.4), 0.12))


def chest_open():
    sparkle = mix(*[at(ping(f, 0.4, 0.12, 0.3), 0.35 + k * 0.07) for k, f in enumerate((1047, 1319, 1568, 2093))])
    return mix(creak(0.35, 150, 80) * 0.6, sparkle)


def coin():
    return mix(ping(988, 0.06, 1, 0.3, True), at(ping(1319, 0.25, 0.08, 0.3, True), 0.06))


def key_pickup():
    return mix(*[at(ping(f, 0.3, 0.09, 0.5), k * 0.06) for k, f in enumerate((1568, 2093, 2637))])


def portal():
    d = 1.6
    x = t(d)
    ph = 2 * np.pi * np.cumsum(220 + 60 * np.sin(2 * np.pi * 1.5 * x)) / SR
    tone_ = (np.sin(ph) + 0.5 * np.sin(ph * 1.5) + 0.3 * np.sin(ph * 2.01)) * 0.4
    air = band(noise(d), 800, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * x)) * 0.5
    return (tone_ + air) * np.hanning(len(x))


def lever():
    clack = thud(700, 350, 0.05, 0.5) + band(noise(0.05), 2000, 6000) * env(int(SR * 0.05), 0.001, 0.008)
    return mix(creak(0.15, 200, 120) * 0.5, at(clack, 0.15), at(thud(120, 60, 0.15, 0.6), 0.17))


def step():
    return low(noise(0.08), 900) * env(int(SR * 0.08), 0.003, 0.02) * 1.5


def dialog_blip():
    return ping(660, 0.04, 0.02, 0.3, True)


def level_up():
    return mix(*[at(ping(f, 0.18, 0.1, 0.25, True), k * 0.09) for k, f in enumerate((523, 659, 784, 1047))])


def poison():
    return mix(*[at(sweep(rng.uniform(200, 400), rng.uniform(600, 900), 0.08) * env(int(SR * 0.08), 0.005, 0.03) * 0.4, k * 0.11) for k in range(5)])


def freeze():
    return mix(break_crystal() * 0.6, high(noise(0.5), 4000) * env(int(SR * 0.5), 0.05, 0.15) * 0.6)


def parry():
    """막기: 쇠끼리 부딪는 금속성 쨍(밝은 잡음 터짐 + 촘촘한 비조화 배음, 짧게 울림)"""
    fs = (1730, 2390, 2870, 3620, 4410, 5530, 6970)
    ring = sum(ping(f, 0.5, 0.06 + 0.12 / (i + 1), 0.22 / (1 + i * 0.4)) for i, f in enumerate(fs))
    clash = band(noise(0.12), 2500, 9000) * env(int(SR * 0.12), 0.0005, 0.03) * 1.6
    return mix(clash, ring, thud(240, 120, 0.08, 0.4))


def execute():
    """처형 마무리: 무거운 베기 + 낮게 떨어지는 쿵 + 길게 꺼지는 울림"""
    tail = low(noise(1.2), 400) * env(int(SR * 1.2), 0.02, 0.35) * 0.5
    return mix(slash(), at(hit_heavy(), 0.12), at(thud(90, 28, 0.9, 1.4), 0.12), at(tail, 0.12))


def fanfare():
    """승리 팡파르: 도-미-솔-도 펄스 상승 뒤 으뜸화음을 길게"""
    run = [at(ping(f, 0.16, 0.08, 0.22, True), k * 0.11) for k, f in enumerate((523, 659, 784))]
    chord = [at(ping(f, 0.9, 0.4, 0.2, True), 0.33) for f in (523, 659, 784, 1047)]
    return mix(*run, *chord, at(thud(200, 120, 0.2, 0.5), 0.33))


SOUNDS = {f.__name__: f for f in (hit, hit_heavy, crit, slash, arrow_shoot, arrow_hit, magic_cast, magic_hit, fireball, explosion, boss_roar,
                                  break_wood, break_pot, break_crystal, door_open, door_locked, unlock, chest_open, coin, key_pickup,
                                  portal, lever, step, dialog_blip, level_up, poison, freeze,
                                  parry, execute, fanfare)}   # 새 소리는 끝에(같은 씨앗 순서라 앞 소리는 그대로)


def save(name, y):
    y = np.concatenate([y, np.zeros(int(SR * 0.02))])
    fade = int(SR * 0.01)
    y[-fade:] *= np.linspace(1, 0, fade)   # 끝 딸깍 방지
    y = y / np.abs(y).max() * 0.89          # 정점 약 -1 dBFS
    path = ROOT / "sounds" / f"{name}.wav"
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name, f in SOUNDS.items():
        y = f()
        assert np.isfinite(y).all() and np.abs(y).max() > 0, name
        print("✓", save(name, y).relative_to(ROOT), f"{len(y) / SR:.2f}s")


if __name__ == "__main__":
    main()
