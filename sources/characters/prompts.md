# 캐릭터 팩 프롬프트

모델 gpt_image_2_6, medium, 1k, 1:1, transparent. 후처리:
`python tools/process.py SHEET packs/characters/DIR --grid 3x3 --size 32 --uniform --anchor bottom --method mode --names ...`
(`--uniform` 시트 안 크기 비율 유지, `--anchor bottom` 발을 바닥에, `--method mode` 가는 선이 뭉개지지 않게)

## 공통 틀 (영웅)
```
Pixel art character sprite sheet for a top-down fantasy RPG: 9 different characters arranged in a strict 3x3 grid,
each character centered in its own equal square cell with generous empty space between cells. Every character is
full body, facing the camera (front view), standing idle, cute chibi proportions with a large head, similar height,
feet at the bottom of the cell. Characters: <목록>. 32x32 pixel art style scaled up, crisp hard pixel edges,
no anti-aliasing, 1-pixel dark outline, limited 32-color palette, top-left light source, consistent style,
fully transparent background, no text, no labels, no grid lines, no shadows on the ground.
```
몬스터 시트는 "9 different enemies ... idle pose, cute chibi game proportions, resting at the bottom of its cell".

- heroes.png: armored knight with sword, archer with bow and green hood, wizard with tall hat and staff, rogue in dark hood with dagger, white-robed cleric with holy staff, muscular barbarian with axe, farmer with straw hat and pitchfork, merchant with backpack, blacksmith with leather apron and hammer
- monsters_a.png → monsters: green slime blob, purple bat with spread wings, giant grey rat, skeleton warrior with rusty sword, green goblin with club, shambling green-skinned zombie, floating white ghost, black giant spider, grey wolf
- monsters_b.png → monsters_2: green orc brute with axe, walking red mushroom creature, fire spirit made of flames, small walking tree creature, mossy stone golem, small red imp with tiny wings, treasure chest monster with teeth and tongue, dark knight in black armor with red eyes, baby green dragon

## 걷기 애니메이션 (knight_walk.png, 2x2)
heroes 생성 작업을 참조 이미지(image_references)로 넣고:
```
Pixel art walk cycle animation frames of the armored knight with sword from the top-left of the reference sheet:
exactly the same character design, colors, proportions and pixel style. 4 frames arranged in a strict 2x2 grid ...
Frame order: 1 left foot forward, 2 feet together passing, 3 right foot forward, 4 feet together passing.
Same size and same vertical position in every frame, feet at the bottom of the cell.
```

## 공격 애니메이션 (knight_attack.png, 2x2)

작업대 훈련장(옆에서 보는 장면)용. 2026-12-10 생성: knight_walk.png를 참조로 올려(image_references), medium·1:1·transparent, count 2 중 배경이 깨끗한 쪽(job a8ec28a7-a4d6-4b12-8e96-4bbb364adf48). 프롬프트(실제로는 머리색·갑옷색과 '무릎 굽힘' 등을 조금 더 적음):
```
Pixel art sword attack animation frames of the armored knight with sword from the reference sheet:
exactly the same character design, colors, armor, hair and pixel style, but seen from the SIDE, facing RIGHT.
4 frames arranged in a strict 2x2 grid, each frame centered in its own equal square cell with generous empty space.
Frame order: 1 ready stance, sword held in front; 2 wind-up, sword raised high behind the head;
3 swing, sword slashing forward and down, body leaning forward; 4 follow-through, sword low in front, weight on front foot.
Same body size and same vertical position in every frame, feet at the bottom of the cell, sword fully inside the cell.
32x32 pixel art style scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline,
limited 32-color palette, fully transparent background, no text, no labels, no grid lines, no motion blur, no slash effect.
```
후처리: `python tools/process.py sources/characters/knight_attack.png packs/characters/knight_attack --grid 2x2 --size 32 --uniform --anchor bottom --method mode --names knight_attack_1,knight_attack_2,knight_attack_3,knight_attack_4`
(Seedream이면 배경 키 `--key b23c70 --key-tol 60` 추가)

## 4방향 걷기 (2026-12-10, gpt_image_2_6 medium 1:1 transparent, 참조 = refs/<이름>.png)

```
Pixel art 4-direction walk cycle sprite sheet of the character in the reference image (<짧은 묘사>): exactly the same character design, colors, proportions and pixel style. Strict 4x4 grid of 16 equal square cells with generous empty space between cells. Row 1: walking DOWN toward the camera (front view). Row 2: walking LEFT (side view facing left). Row 3: walking RIGHT (side view facing right). Row 4: walking UP away from the camera (back view, <뒤에서 보이는 것>). Each row has 4 frames in order: left foot forward, passing, right foot forward, passing. Same body size and same vertical position in every cell, feet at the bottom of the cell, character centered in its cell. Cute chibi proportions with a large head like the reference. 32x32 pixel art style scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline, limited 32-color palette, top-left light source, fully transparent background, no text, no labels, no arrows, no grid lines, no shadows on the ground.
```

네 발 짐승·날짐승·슬라임·미믹은 동작만 바꿈(scurry/trot/wing-flap/squash-and-stretch hop/floating). 이펙트·장식·HUD 시트는 `sources/icons/magic.png`를 화풍 참조로 씀.


## 전투 자세 (대기·공격·피격·쓰러짐, 4×4)

참조: 4방향 걷기 원본 시트 또는 refs. 줄마다 동작만 바꿈(캐릭터마다 공격 내용은 무기에 맞춤).

```
Pixel art combat animation sprite sheet of the character in the reference image (<묘사>): exactly the same character design, colors, proportions and pixel style. Strict 4x4 grid of 16 equal square cells with generous empty space between cells. Every cell shows the character in side view facing RIGHT. Row 1: idle breathing loop, 4 frames (neutral, body rises slightly, neutral, body lowers slightly). Row 2: attack, 4 frames (<공격 4단계>). Row 3: hurt, 4 frames (recoil backward with a pained expression, flinch, start recovering, back to fighting stance). Row 4: death, 4 frames (staggering, falling backward, lying on the ground, lying flat and still). Same body size in every cell, feet on the bottom of the cell, character centered in its cell. Cute chibi proportions with a large head like the reference. 32x32 pixel art style scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline, limited 32-color palette, top-left light source, fully transparent background, no text, no labels, no grid lines, no shadows on the ground, no blood.
```

## 마을 주민·동물 (2026-12-10, gpt_image_2_6 medium 1:1 transparent, 참조 = heroes.png)

공통 틀은 위 '영웅'과 같고 "for a top-down fantasy RPG village, in exactly the same pixel art style, proportions and palette as the reference sheet"를 붙임.
- village/npc_a.png → villagers: young woman merchant (headscarf, apron, coin pouch), fortune teller (purple hooded robe, crystal ball), training master (headband, sleeveless tunic, wooden sword), village boy (slingshot), village girl (pigtails, doll), plump innkeeper (mustache, apron, key ring), tavern bartender (vest, beer mug), healer woman (white and green robes, medicine bag), librarian (round glasses, thick book)
- village/npc_b.png → villagers: village chief (white beard, green robe, cane), town guard (steel helmet, blue tabard, spear), guild receptionist (brown uniform, clipboard), banker (suit, monocle, coin bag), stable keeper (overalls, horse brush), grandmother (grey bun, shawl, knitting), grandfather (flat cap, cardigan, stick), bard (feathered hat, lute), fisherman (rain hat, fishing rod)
- village/npc_c.png → villagers 2 + animals: flower girl (straw hat, flower basket), wandering peddler (big backpack, lantern), orange tabby cat, small brown dog, white chicken, dairy cow, brown horse, white sheep, pink pig ("animals are smaller")
- 처리: `--grid 3x3 --size 32 --uniform --anchor bottom --method mode` (사람·동물이 한 시트라 크기 비율 유지)
- 참조 크롭: `refs/<이름>.png` (시트 칸 내용 영역 그대로)

4방향 걷기 27장(`walk4/<이름>.png`)은 위 '4방향 걷기' 틀 그대로, 노인은 "slow elderly walk (leaning on the cane)", 네 발 짐승은 "four-legged trotting walk cycle, paws at the bottom", 닭은 "bobbing two-legged chicken walk with head pecking forward".
전투 자세 2장(`combat/town_guard.png` 창 찌르기, `combat/training_master.png` 목검 내려치기)은 위 '전투 자세' 틀.
