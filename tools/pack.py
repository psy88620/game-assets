"""배포 파일을 만든다: 팩별 ZIP + 전체 ZIP + itch.io 표지(630×500) + 갤러리용 assets.json.

사용: python tools/pack.py   → dist/ 에 생성 (dist는 git에 넣지 않는다)
"""
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
COVER = (630, 500)
BG = (36, 30, 44, 255)
README = """{title} — CC0 pixel art game assets

License: CC0 1.0 (public domain). Use anywhere, including commercial games. No credit required.
Icons and characters were generated with AI (Higgsfield, GPT Image 2.6), then re-gridded to true
pixels and remapped to one shared 32-color palette (palette.hex) so every pack fits together.
Dungeon, cave, lava and poison tiles, training dummy, open chest, shadows and floor decals, boss bar,
cooldown overlay and the castle, forest and cave backgrounds are hand-placed pixels drawn by code
(tools/draw.py, tools/draw_ui.py, tools/draw_town.py, tools/draw_combat.py) with the same palette.

Sizes: icons/characters/effects/objects/ui 32x32, bosses/portraits/buildings 64x64, tiles 16x16, backgrounds 440x225. Transparent PNG, no semi-transparent pixels.
Sounds: sounds/*.wav, retro synth effects made in code (tools/sfx.py), 44.1 kHz mono 16-bit; sounds/kenney/ are 12 real impact recordings by Kenney (CC0).
Music: music/*_loop.wav, 3 seamless 8-second chiptune loops (town, dungeon, boss) made in code (tools/music.py), 22.05 kHz mono.
Source & tools: https://github.com/psy88620/game-assets
"""


def assets(pack_dir: Path) -> list[Path]:
    return sorted(p for p in pack_dir.rglob("*.png") if not p.name.startswith("_"))


def sounds() -> list[Path]:
    """효과음(sounds/)과 배경음악 루프(music/)."""
    return (sorted((ROOT / "sounds").rglob("*.wav")) + sorted((ROOT / "music").glob("*.wav"))
            + sorted((ROOT / "sounds").rglob("LICENSE.txt")))


def write_zip(path: Path, title: str, pack_dirs: list[Path], with_sounds: bool = False) -> int:
    count = 0
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for wav in sounds() if with_sounds else []:
            z.write(wav, wav.relative_to(ROOT).as_posix())
            count += wav.suffix == ".wav"
        for pack in pack_dirs:
            for png in assets(pack):
                z.write(png, png.relative_to(ROOT / "packs"))
                count += 1
            preview = pack / "_preview.png"
            if preview.exists():
                z.write(preview, f"{pack.name}/preview.png")
        z.write(ROOT / "LICENSE", "LICENSE.txt")
        z.write(ROOT / "palette.hex", "palette.hex")
        z.writestr("README.txt", README.format(title=title))
    return count


def cover(images: list[Image.Image], path: Path) -> None:
    """에셋을 확대해 표지 크기에 꽉 차게 격자로 늘어놓는다."""
    side = images[0].width
    best = None
    for scale in range(6, 1, -1):          # 가장 크게 확대하면서 모두 들어가는 배율
        cell = side * scale
        cols, rows = COVER[0] // cell, COVER[1] // cell
        if cols * rows >= len(images):
            best = (scale, cols, rows)
            break
    scale, cols, rows = best or (2, COVER[0] // (side * 2), COVER[1] // (side * 2))
    cell = side * scale
    shown = images[: cols * rows]
    used_rows = (len(shown) + cols - 1) // cols
    ox, oy = (COVER[0] - cols * cell) // 2, (COVER[1] - used_rows * cell) // 2
    img = Image.new("RGBA", COVER, BG)
    for i, a in enumerate(shown):
        big = a.resize((cell, cell), Image.NEAREST)
        img.alpha_composite(big, (ox + (i % cols) * cell, oy + (i // cols) * cell))
    img.save(path)


ANIM_SUFFIX = ("_walk", "_attack", "_walk4", "_combat")
ANIM_GROUPS = {"coin_spin", "gem_sparkle", "chest_opening", "potion_bubble", "torch_flame", "campfire", "door_opening", "banner", "water_anim", "lamp_light",
               "lava_anim", "poison_anim", "cooldown", "break_crate", "break_pot", "break_barrel", "break_crystal",
               "door_wood", "door_locked", "exit_portal", "lever", "chest_wood", "chest_silver", "chest_gold"}
COMBAT_ORDER = ["idle", "attack", "hurt", "death"]
# 영웅(기사 먼저) → 주민 순서. 갤러리·작업대가 이 순서로 보여 줌
HERO_ORDER = ["knight", "archer", "wizard", "rogue", "cleric", "barbarian", "blacksmith", "farmer", "merchant"]


def is_anim(pack: Path, group: Path) -> bool:
    return group.name.endswith(ANIM_SUFFIX) or group.name in ANIM_GROUPS or pack.name == "effects"


def frames(group: Path) -> list[Path]:
    """전투 묶음은 대기·공격·피격·쓰러짐 순(시트 줄 순서)으로."""
    fs = assets(group)
    if group.name.endswith("_combat"):
        fs.sort(key=lambda p: (COMBAT_ORDER.index(p.stem.split("_")[-2]), p.stem))
    if group.name == "heroes":
        fs.sort(key=lambda p: HERO_ORDER.index(p.stem) if p.stem in HERO_ORDER else 99)
    return fs


def write_manifest(packs: list[Path]) -> None:
    """갤러리 페이지(index.html)가 읽는 assets.json. 저장소 루트 기준 상대 경로."""
    data = {
        "palette": (ROOT / "palette.hex").read_text().split(),
        "packs": [
            {
                "name": pack.name,
                "size": Image.open(assets(pack)[0]).width,
                "groups": [
                    {
                        "name": group.name,
                        "animation": is_anim(pack, group),
                        "files": [p.relative_to(ROOT).as_posix() for p in frames(group)],
                    }
                    for group in sorted(d for d in pack.iterdir() if d.is_dir())
                ],
            }
            for pack in packs
        ],
        "sounds": [p.relative_to(ROOT).as_posix() for p in sounds() if p.suffix == ".wav"],   # 갤러리 소리 미리듣기
    }
    (ROOT / "assets.json").write_text(json.dumps(data, indent=1), encoding="utf-8")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    DIST.mkdir(exist_ok=True)
    packs = [d for d in sorted((ROOT / "packs").iterdir()) if d.is_dir() and assets(d)]
    write_manifest(packs)
    for pack in packs:
        n = write_zip(DIST / f"game-assets-{pack.name}.zip", f"Game Assets: {pack.name}", [pack])
        stills = [p for p in assets(pack) if not is_anim(pack, p.parent) or (pack.name == "effects" and p.stem.endswith("_2"))]   # 애니메이션 프레임은 표지에서 뺀다
        stills = stills or [frames(g)[0] for g in sorted(d for d in pack.iterdir() if d.is_dir())]   # 모두 애니메이션인 팩(보스)은 묶음마다 첫 프레임
        if Image.open(stills[0]).width <= 64:   # 배경처럼 큰 그림은 격자 표지를 만들지 않음
            cover([Image.open(p) for p in stills], DIST / f"cover-{pack.name}.png")
        print(f"{pack.name}: {n}개 → game-assets-{pack.name}.zip, cover-{pack.name}.png")
    n = write_zip(DIST / "game-assets-sounds.zip", "Game Assets: sounds", [], with_sounds=True)
    print(f"sounds: {n}개 → game-assets-sounds.zip")
    n = write_zip(DIST / "game-assets-all.zip", "Game Assets (all packs)", packs, with_sounds=True)
    print(f"전체: {n}개 → game-assets-all.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
