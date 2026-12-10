# 건물·마을 소품·표정 프롬프트 (2026-12-10)

모델 gpt_image_2_6, medium, 1:1, transparent. 참조: 건물·소품은 `sources/objects/decor.png`, 표정은 `sources/ui/hud.png`.

## 건물 (`buildings_a.png` → packs/buildings/town, `buildings_b.png` → landmarks), 64px
```
Pixel art building sprite sheet for a top-down fantasy RPG village (3/4 top-down view like classic 16-bit RPG towns), in exactly the same pixel art style and palette as the reference sheet: 9 different village buildings arranged in a strict 3x3 grid, each building centered in its own equal square cell with generous empty space between cells, each building complete with roof, walls, a visible front door at the bottom and windows, standing on its base at the bottom of the cell. Buildings in reading order: <목록>. All buildings drawn at a consistent scale. Pixel art scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline, limited 32-color palette, top-left light source, fully transparent background, no ground tiles, no text, no letters, no labels, no grid lines.
```
- a: cottage (red roof, chimney), general store (awning, crates), tavern (timber frame, mug sign), inn (two stories, bed sign), blacksmith forge (stone chimney, furnace, anvil), healer clinic (green cross), library (arched windows, book sign), town hall (clock, flag), training hall (yard fence, sword sign)
- b: stone church (bell tower, stained glass), wizard tower (purple pointed roof, stars), adventurers guild (shield and crossed swords), bank/warehouse (iron door, coin), horse stable (hay loft), castle town gate (two watchtowers), town fountain, farmhouse with windmill, wishing well
- 처리: `--grid 3x3 --size 64 --uniform --anchor bottom --method mode`

## 밤 (`*_night.png` → *_night/), 참조 = 낮 시트 생성 작업
```
The exact same 9 village buildings from the reference sheet, in the same strict 3x3 grid layout, same positions, same shapes, same sizes and same pixel art style, but at NIGHT: colors shifted to cool dark blue and purple moonlit tones, every window glowing warm bright yellow-orange, ... fully transparent background, no ground, no sky, no stars, no text, no letters, no labels, no grid lines.
```
- 마을회관 깃발이 대장간 칸으로 넘어와 대장간 아래에 붙음 → 대장간(낮·밤) 아래 11줄을 지우고 바닥에 다시 맞춤(깃발 끝은 마을회관에서 잘림)

## 마을 소품 (`sources/objects/town_props.png` → objects/town), 4x4
hanging shop signs (sword, potion, bed, beer mug, sack, green cross), iron street lamp, bench, mailbox, clothesline, market stall, flower bed, haystack, hand cart, firewood, quest notice board. 처리: `--anchor bottom --method mode` (칸마다 꽉 채움)

## 움직이는 소품 (`sources/objects/town_anim.png`), 4x4, `--uniform`
Row 1 street lamp lighting up 4 frames → objects/lamp_light, Row 2 wheat growing 4 stages → crop_wheat, Row 3 carrot 4 stages → crop_carrot, Row 4 the same tree in four seasons → tree_seasons

## 표정 (`sources/ui/emotes.png` → ui/emotes), 4x4, `--uniform --method mode`
each emote inside a small white rounded speech bubble with a tail: ! ? heart sweat … music angry-vein idea-bulb Zzz star coin sad happy check X storm-cloud
