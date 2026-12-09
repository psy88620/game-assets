# 기준 그림 (0단계)

- 모델: gpt_image_2_6, 1k, 1:1, background=transparent
- `anchor_low.png` = quality low (0.75크레딧), `anchor_medium.png` = quality medium (1크레딧)
- 추천: 보통(medium) 품질 — 낮음은 줄인 뒤에도 두루마리·동전에 잡티가 남음

## 프롬프트 (아이콘 시트 공통 틀 — 아이템 목록만 바꿔 쓴다)

```
Pixel art sprite sheet of 16 fantasy RPG inventory item icons arranged in a strict 4x4 grid,
each icon centered in its own equal square cell with generous empty space between cells.
Items: iron sword, wooden shield, red health potion, blue mana potion, gold coin pile,
green emerald, leather boots, iron helmet, magic staff, bow, arrow bundle, bread loaf,
red apple, old scroll, brass key, treasure chest.
32x32 pixel art style scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline,
limited 32-color palette, top-left light source, consistent style across all icons,
fully transparent background, no text, no labels, no grid lines.
```

## 후처리

```
python tools/process.py sources/anchor/anchor_medium.png OUT --grid 4x4 --size 32 \
  --names iron_sword,wooden_shield,health_potion,mana_potion,gold_coins,emerald,leather_boots,iron_helmet,magic_staff,bow,arrows,bread,apple,scroll,brass_key,treasure_chest
```
