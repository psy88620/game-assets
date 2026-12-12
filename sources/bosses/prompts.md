# v1.5 전투·던전 보강 (2026-12-12)

모두 gpt_image_2_6, medium, 1k, 1:1, background transparent, 시트당 1크레딧(13장 + 샘플 1장 = 14크레딧, 남은 약 78).
참조: 보스 = `characters/monsters_b.png`, 이펙트 = `effects/fx_strikes.png`, 부서지는 소품 = `objects/decor.png`,
상태 아이콘 = `icons/magic.png`, 초상화 = `characters/heroes.png`.

## 보스 64px (`bosses/<이름>_combat`, 대기·공격·피격·쓰러짐)

```
Pixel art BOSS combat animation sprite sheet: <보스 묘사>, in exactly the same pixel art style, outline and palette as the reference monster sheet, but drawn as a 64x64 boss, much bigger and more detailed than the small monsters. Strict 4x4 grid of 16 equal square cells with generous empty space between cells. Every cell shows the <보스> in side view facing RIGHT. Row 1: idle ... Row 2: attack ... Row 3: hurt ... Row 4: death ... Same body size in every cell, feet on the bottom of the cell, centered in its cell and filling most of the cell. 64x64 pixel art style scaled up, crisp hard pixel edges, no anti-aliasing, 1-pixel dark outline, limited 32-color palette, top-left light source, fully transparent background, no text, no labels, no grid lines, no shadows on the ground, no blood.
```
- dragon.png: huge adult red fire dragon (horns, wings, armored belly). 공격 = 숨 들이쉬고 불 뿜기
- lich.png: undead lich king (crown, purple robe, skull staff with green flame). 공격 = 지팡이로 초록 마법
- slime_king.png: giant green King Slime with a crown. 공격 = 뛰어올라 내려찍기
- 처리: `process.py <시트> packs/bosses/<이름>_combat --grid 4x4 --size 64 --uniform --anchor bottom --method mode`

## 이펙트 (`effects/…`, 처리 `--anchor center --uniform`)
- `effects/fx_status_loop_a.png`: 줄마다 캐릭터 위에서 반복되는 4프레임 — burn, poison, freeze, stun
- `effects/fx_status_loop_b.png`: buff(금빛 오라), curse, sleep(Z), charm(하트)
- `effects/fx8_*.png`: "Rows 1 and 2 together are ONE 8-frame …, Rows 3 and 4 together are ONE 8-frame …"
  slash+explosion, hit_spark+critical_hit, fireball(반복 투사체)+lightning_strike → `<이름>_8f`
  hit_spark_8f_8은 처리 후 비어서 7번 프레임을 2px 바둑판으로 솎아 만듦
- `effects/fx_dust.png`: footstep_dust, landing_dust, death_poof, dash_trail

## 소품·아이콘·초상화
- `objects/breakables.png` → `objects/break_<crate|pot|barrel|crystal>` 멀쩡함·금 감·부서짐·잔해 (`--uniform --anchor bottom --method mode`)
- `icons/status.png` → `icons/status` 16개 (기본 처리)
- `portraits/heroes_{a,b,c}.png` → `portraits/<영웅>/<영웅>_{neutral,happy,angry}` 3×3, 64px 흉상
  (`--grid 3x3 --size 64 --uniform --anchor bottom --method mode`). 마법사는 참조대로 은발 여성 마법사로 나옴(원래 32px와 같음)

## 코드로 찍은 것 (`tools/draw_combat.py`, AI 없음)
`tiles/cave`(오토타일 13), `tiles/lava_anim`·`tiles/poison_anim`(4프레임), `tiles/dungeon`에 계단 위·아래·함정 발판·구덩이·금 간 바닥·이끼 바닥·뼈,
`objects/decals`(그림자 3·그을음·금·점액·물웅덩이·서리), `ui/boss_bar`(좌·가운데·우·채움), `ui/cooldown`(8프레임), `backgrounds/forest`·`backgrounds/cave`(far·mid·near 3겹)

## v1.6 (12-12)
- `bosses/<dragon|lich|slime_king>_walk4.png`: 참조 = 각 보스 전투 시트, 줄 = 아래·왼쪽·오른쪽·위 × 4프레임(드래곤 걷기, 리치 떠다님, 킹 슬라임 깡충). 처리 `--grid 4x4 --size 64 --uniform --anchor bottom --method mode --names <보스>_<방향>_<1-4>`
- `effects/fx_projectiles3.png`: 화살·마법탄·드래곤 화염구·저주 구슬이 오른쪽으로 나는 반복 4프레임 → `effects/proj_<이름>`
- `effects/fx_proj_hits.png`: 같은 넷의 명중 4프레임 → `effects/<이름>_hit` (둘 다 `--anchor center --uniform`)
- `dungeon/dungeon_props.png`: 나무 문 열기·잠긴 문 풀기·출구 포탈(반복)·레버 → `objects/<door_wood|door_locked|exit_portal|lever>`
- `dungeon/chests_keys.png`: 나무·은·금 상자 열기 + 열쇠 4 → `objects/chest_<wood|silver|gold>`, `icons/keys/key_<bronze|silver|gold|boss>`
  첫 시도는 배경이 돌 무늬(알파 250)로 칠해져 나옴 → "FULLY TRANSPARENT EMPTY BACKGROUND: no floor, no stone texture…"를 넣어 다시 만듦
  (둘 다 `--uniform --anchor bottom --method mode`)
