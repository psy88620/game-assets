"""코드로 합성하는 배경음악 루프(CC0, 칩튠풍): python tools/music.py → music/*.wav (22.05kHz mono 16bit)

120BPM, 8분음표 = 0.25초 격자. 4마디(8초)가 끝과 처음이 이어지게(넘친 꼬리는 앞으로 감아 넣음) 만든다.
- town    마을: A장조, 밝은 펄스 선율 + 삼각파 베이스 + 가벼운 하이햇
- dungeon 던전: A단조, 느린 아르페지오 + 낮은 베이스 + 띄엄띄엄 북
- boss    보스: A단조, 빠른 베이스 + 킥·스네어 + 날카로운 선율
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 22050
BEAT = 0.5                      # 4분음표(120BPM)
BARS = 4
LOOP = int(SR * BEAT * 4 * BARS)
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(11)

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name):
    """'A4' 같은 음 이름 → 주파수."""
    return 440 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)


def osc(kind, f, n, duty=0.25):
    ph = (np.arange(n) * f / SR) % 1
    if kind == "pulse":
        return np.where(ph < duty, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    return rng.uniform(-1, 1, n)       # noise


def adsr(n, a=0.005, d=0.08, s=0.6, r=0.05):
    x = np.arange(n) / SR
    dur = n / SR
    e = np.where(x < a, x / a, s + (1 - s) * np.exp(-(x - a) / d))
    return e * np.clip((dur - x) / r, 0, 1)


def put(buf, start_beats, wav):
    """루프 버퍼에 더함. 끝을 넘친 부분은 앞으로 감음(이음새 없음)."""
    i = int(start_beats * BEAT * SR)
    idx = (np.arange(len(wav)) + i) % LOOP
    np.add.at(buf, idx, wav)


def tone(kind, name, beats, vol, duty=0.25, **env):
    n = int(beats * BEAT * SR)
    return osc(kind, hz(name), n, duty) * adsr(n, **env) * vol


def drum(kind, vol):
    n = int(0.18 * SR)
    x = np.arange(n) / SR
    if kind == "kick":
        f = 120 * np.exp(-x * 18) + 45
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14) * vol
    if kind == "snare":
        return (rng.uniform(-1, 1, n) * 0.8 + np.sin(2 * np.pi * 190 * x) * 0.4) * np.exp(-x * 22) * vol
    return rng.uniform(-1, 1, n // 4) * np.exp(-np.arange(n // 4) / SR * 70) * vol   # hat


def seq(buf, notes, kind, vol, step=0.5, **kw):
    """notes: 8분음표 칸마다 음 이름('-'는 쉼, '='는 앞 음 이어감)."""
    i = 0
    while i < len(notes):
        n = notes[i]
        if n in ("-", "="):
            i += 1
            continue
        ln = 1
        while i + ln < len(notes) and notes[i + ln] == "=":
            ln += 1
        put(buf, i * step, tone(kind, n, ln * step, vol, **kw))
        i += ln


def beats(buf, pattern, kind, vol):
    for i, ch in enumerate(pattern):
        if ch == "x":
            put(buf, i * 0.5, drum(kind, vol))


def town():
    b = np.zeros(LOOP)
    mel = ("E5 = C#5 E5 A5 = G#5 F#5 "
           "E5 = C#5 B4 A4 = B4 C#5 "
           "D5 = F#5 = E5 D5 C#5 B4 "
           "C#5 = E5 = A4 = = -").split()
    seq(b, mel, "pulse", 0.16, duty=0.25, d=0.12, s=0.5)
    bass = ("A2 = E3 = A2 = E3 = " "F#2 = C#3 = F#2 = C#3 = " "D2 = A2 = D2 = A2 = " "E2 = B2 = A2 = E3 =").split()
    seq(b, bass, "tri", 0.28, d=0.2, s=0.8)
    beats(b, "x-x-x-x-" * 4, "hat", 0.08)
    beats(b, "x---x---" * 4, "kick", 0.25)
    return b


def dungeon():
    b = np.zeros(LOOP)
    arp = ("A4 C5 E5 C5 A4 C5 E5 C5 " "F4 A4 C5 A4 F4 A4 C5 A4 " "G4 B4 D5 B4 G4 B4 D5 B4 " "E4 G#4 B4 G#4 E4 G#4 B4 E5").split()
    seq(b, arp, "pulse", 0.09, duty=0.125, d=0.1, s=0.3)
    bass = ("A2 = = = = = = = " "F2 = = = = = = = " "G2 = = = = = = = " "E2 = = = = = = =").split()
    seq(b, bass, "tri", 0.3, d=0.6, s=0.7, r=0.2)
    beats(b, "x-------" + "x-----x-" + "x-------" + "x---x---", "kick", 0.3)
    return b


def boss():
    b = np.zeros(LOOP)
    bass = ("A2 A2 A3 A2 A2 A3 G2 G3 " "F2 F2 F3 F2 F2 F3 E2 E3 " "A2 A2 A3 A2 A2 A3 C3 C4 " "E2 E2 E3 E2 G#2 G#3 E2 E3").split()
    seq(b, bass, "pulse", 0.14, duty=0.5, d=0.06, s=0.4)
    mel = ("A4 = = C5 B4 = A4 G4 " "F4 = = = E4 = = = " "A4 = C5 = E5 = D5 C5 " "B4 = = = G#4 = E4 =").split()
    seq(b, mel, "pulse", 0.13, duty=0.25, d=0.15, s=0.6)
    beats(b, "x-x-x-x-" * 4, "kick", 0.32)
    beats(b, "--x---x-" * 4, "snare", 0.22)
    beats(b, "xxxxxxxx" * 4, "hat", 0.05)
    return b


TRACKS = {"town": town, "dungeon": dungeon, "boss": boss}


def write(path, x):
    x = x / np.abs(x).max() * 0.89          # 약 -1 dBFS
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name, f in TRACKS.items():
        x = f()
        seam = abs(x[-1] - x[0]) / np.abs(x).max()
        write(ROOT / "music" / f"{name}_loop.wav", x)
        print(f"✓ music/{name}_loop.wav  {len(x) / SR:.1f}s  이음새 차이 {seam:.3f}")


if __name__ == "__main__":
    main()
