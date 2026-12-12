# 작업 인계 (2026-12-10)

다음에 이어서 작업할 때 이 문서부터 읽는다.

## 현재 상태

| 단계 | 내용 | 상태 |
|---|---|---|
| 0 | 스타일 기준·32색 팔레트(`palette.hex`)·처리 도구 | 완료 |
| 1 | 아이콘 32px 96개 (`packs/icons/` 6분류 × 16) | 완료, v1.0 배포 |
| 2 | 캐릭터 32px 27종 + 기사 걷기 4프레임 (`packs/characters/`) | 완료, v1.0 배포 |
| 3 | 타일 16px | 던전 6종 완료(코드로 찍음, `tools/draw.py`). AI 지형 타일은 시험 1장만 함 (아래) |
| 4 | UI(버튼·창·체력바 등) | HUD 16 + 창·버튼·막대·숫자 글꼴 완료 (`tools/draw_ui.py`) |

- 저장소: https://github.com/psy88620/game-assets
- 갤러리: https://psy88620.github.io/game-assets/ (`index.html`이 `assets.json`을 읽음)
- 릴리스: v1.3 (최신, 1267장, 이펙트 36종), v1.2, v1.1, v1.0
- itch.io: 소개 문구는 준비됨(`dist/itch-page.md`, git 제외). 업로드는 직접 해야 함.

## 2026-12-10: gamefx-workbench 연동

- 작업대(https://github.com/psy88620/gamefx-workbench)가 이 저장소의 `packs/`를 통째로 복사해 '도트' 그림체와 에셋 탭에 씀.
  여기서 그림을 바꾸면 작업대 폴더에서 `node sync-px.js ../game-assets`를 돌리고 작업대도 커밋·공개.
- `tools/draw.py`(AI 없이 팔레트 번호로 찍음): `tiles/dungeon` 6종, `characters/props` 허수아비 4자세,
  `icons/extras/chest_open`(treasure_chest 뚜껑을 들어 올림), `backgrounds/castle/castle_night`(440×225).
- `check.py`: `backgrounds` 팩(크기 자유) 추가, Pillow 버전에 따라 `get_flattened_data`/`getdata` 둘 다 됨.
- `pack.py`: 64px보다 큰 팩(배경)은 격자 표지를 만들지 않음. README.txt에 코드로 찍은 그림 표시.
- 갤러리: Tiles·Backgrounds 탭, 정사각형이 아닌 그림은 비율 유지·실제 크기 표시.
- 기사 공격 4자세(옆모습) `characters/knight_attack/` 완료(gpt_image_2_6, 프롬프트는 `sources/characters/prompts.md` 맨 아래).
  `pack.py`가 `_attack` 묶음도 애니메이션으로 표시. 크레딧 약 199 남음(2026-12-10).
- `process.py`도 Pillow 버전 호환으로 고침.
- 릴리스 v1.0 ZIP에는 새 그림이 없음. 새 릴리스(v1.1)에 `dist/*.zip`(tiles·backgrounds 포함)을 올려야 함.

## 작업 순서 (에셋 추가할 때)

1. 시트 생성 → 원본을 `sources/<팩>/`에, 프롬프트를 `sources/<팩>/prompts.md`에 저장
2. `python tools/process.py <시트> packs/<팩>/<분류> --grid 4x4 --size 32 --names a,b,...`
   - 아이콘: 기본값(average)
   - 캐릭터: `--uniform --anchor bottom --method mode`
   - 투명 배경이 없는 시트: `--key RRGGBB --key-tol 60`
   - 타일: `--size 16 --margin 0 --method mode`
3. `python tools/check.py` — 크기·투명도(0/255)·팔레트 색만 쓰는지 검사, 문제 0이어야 함
4. `python tools/pack.py` — `assets.json`, 표지, `dist/` ZIP 생성
5. 커밋·푸시 → 갤러리 자동 반영. 배포는 새 릴리스에 `dist/*.zip` 첨부

## 생성 방법 두 가지

**A. Higgsfield MCP (크레딧 사용)** — 지금까지 v1.0을 만든 방법
- `gpt_image_2_6`, 품질 medium, 1k, 1:1, `background: transparent`, 시트당 1크레딧
- 투명 배경이 바로 나오고 그림체가 v1.0과 같다. 크레딧이 들어오면 이 방법을 권장.
- 남은 크레딧 약 2. 타일·UI에 5~6크레딧 필요.

**B. Higgsfield 웹 + Seedream 4.5 무제한 (크레딧 0)** — 2026-12-09 시험
- 웹 이미지 생성 화면에서 모델 Seedream 4.5 선택, 프롬프트 아래 "무제한" 스위치 켜기
  (Relax 대기열, 1장 약 3분). MCP로는 무제한 불가.
- 참조 이미지: 레퍼런스 → "생성" 탭에서 이전 시트 선택(업로드 불필요)
- 원본 받기: 썸네일 주소의 `_min.webp`를 `.png`로 바꾸면 2048px 원본
- 투명 배경 옵션 없음. 자홍색 배경을 요청해도 (178,60,112)로 나와서 `--key b23c70`로 지움
- 사람이 쓰는 속도로 한 장씩. 대량 자동 생성은 약관상 제한·정지 위험.

## 타일 시험 결과 (`sources/tiles/terrain_seedream.png`)

- 16종 시트. 3×3 반복으로 이음새 확인:
  - 괜찮음: 풀, 얕은 물, 눈, 용암, 밀밭, 늪
  - 문제: 흙길·모래(무늬가 경계에서 끊김), 이끼 벽·돌바닥(어두운 테두리 남음),
    던전 바닥(아치가 그려짐), 깊은 물(팔레트 변환에서 보라색)
- 모델이 테두리와 튀어나온 풀잎을 그려서 `find_cells` 칸 인식이 어긋남.
  4×4 균등 분할 + 각 칸 내용 영역에서 8% 안쪽을 정사각형으로 자르니 해결됨.
  → 이 처리를 `process.py`에 타일 모드로 넣을 것 (아직 안 함, 시험은 임시 스크립트)
- `packs/tiles/`에는 아직 아무것도 넣지 않음

## 2026-12-10 (2): 4방향 걷기·이펙트·사물·UI (에셋 655장)

- gpt_image_2_6로 시트 31장(약 23크레딧, 남은 크레딧 약 175): 캐릭터 27종 4방향 걷기, 이펙트 시트 3장, 장식 1장, HUD 1장.
  원본 시트는 `sources/characters/walk4/`, `sources/effects/`, `sources/objects/`, `sources/ui/`.
- 걷기 프롬프트 요령: `sources/characters/refs/<이름>.png`(32px 결과에 맞춘 원본 크롭)를 raw.githubusercontent 주소로
  `media_import_url` → `image_references`. "Strict 4x4 grid … Row 1 DOWN, Row 2 LEFT, Row 3 RIGHT, Row 4 UP (back view)" (전문은 prompts.md).
  처리: `process.py <시트> packs/characters/<이름>_walk4 --grid 4x4 --size 32 --uniform --anchor bottom --method mode --names <이름>_<방향>_<n>…`
- barbarian 참조 그림은 Higgsfield 검열에 걸림 → 기사 참조 + 글 설명으로 새로 그림(원래 32px 야만전사와 조금 다름).
- blacksmith는 오른쪽 줄도 왼쪽을 봐서 `right_n` = `left_n` 좌우 반전으로 바꿈. 좌우 점검 스크립트는 왼쪽 프레임을 뒤집어 오른쪽과 비교.
- 이펙트: `packs/effects/<효과>/<효과>_1..4`(묶음마다 애니메이션), 처리는 `--anchor center --uniform`. 충격파 4프레임은 거의 비어 있음.
- `check.py` SIZES에 effects·objects·ui(32px). `pack.py`: `_walk4` 묶음과 effects 팩을 애니메이션으로, 표지에서 애니메이션 프레임 제외.
- 갤러리: Effects·Objects·UI 탭, 4방향 걷기는 고른 방향만 재생, 작업대 에셋 화면으로 가는 링크, Effects ZIP 버튼.
- 릴리스 v1.1 배포함(12-10, 1179장, ZIP 8개). 다음 릴리스도 같은 명령:
  `gh release create v1.x dist/*.zip -R psy88620/game-assets` (갤러리 버튼은 releases/latest를 가리킴).

## 2026-12-10 (3): 전투 자세·움직이는 사물·UI·오토타일 (에셋 1179장)

- gpt_image_2_6 시트 29장(약 22크레딧, 남은 크레딧 약 145): 27종 전투 자세 `sources/characters/combat/<이름>.png`,
  움직이는 아이템 `sources/objects/items_anim.png`, 움직이는 사물 `sources/objects/props_anim.png`.
  참조는 4방향 걷기 원본 시트(`sources/characters/walk4/<이름>.png`) 또는 기존 refs. 프롬프트는 prompts.md.
  처리: `process.py <시트> packs/characters/<이름>_combat --grid 4x4 --size 32 --uniform --anchor bottom --method mode --names <이름>_<idle|attack|hurt|death>_<n>…`
  27종 모두 오른쪽을 보는지 눈으로 확인함(미믹은 정면에 가까움).
- 움직이는 아이템·사물은 묶음 하나가 애니메이션 하나: `icons/coin_spin` `gem_sparkle` `chest_opening` `potion_bubble`, `objects/torch_flame` `campfire` `door_opening` `banner`.
- `tools/draw_ui.py`(새로): `ui/windows` `ui/buttons` `ui/bars` `ui/font`, `tiles/grass` `tiles/shore` `tiles/water_anim`.
- `pack.py`: `is_anim()`(접미사 _walk·_attack·_walk4·_combat + ANIM_GROUPS 이름 + effects 팩), `_combat`은 대기·공격·피격·쓰러짐 순으로 매니페스트에 적음.
- 갤러리: 전투·움직이는 묶음 이름, 고른 프레임과 같은 동작 줄만 재생.

## 2026-12-10 (4): 기사 옆모습 정리 (에셋 1171장)

- 기사 옆 걷기(`knight_walk/`)·옆 공격(`knight_attack/`) 삭제: 4방향 걷기·전투 자세로 대신함. v1.2 릴리스부터 빠짐(v1.1 ZIP에는 남아 있음).
  갤러리 위쪽 걷는 기사와 README 움짤은 `knight_walk4/knight_right_*`, `knight_walk4/_walk.gif`.
- `pack.py` HERO_ORDER: 영웅 기사·궁수·마법사·도적·사제·야만전사 → 주민 대장장이·농부·상인 순으로 매니페스트에 적음.

## 2026-12-10 (5): 화려한 이펙트 24종 (에셋 1267장)

- 시트 6장 `sources/effects/fx_{elements,arcane,strikes,status,rewards,projectiles2}.png`, 참조는 `fx_magic.png`(style), 약 4.5크레딧(남은 약 133).
  프롬프트: "… same pixel art style … but much more flashy and spectacular: bright saturated colors, glowing cores, sparkles … Row N: <이름>, <4프레임 설명>".
- 처리 `--anchor center --uniform`. 뒤처리: 테두리 투명과 이어진 무채색 어두운 칸(배경 찌꺼기)을 지움(마법진 3프레임의 사각 배경 등). 운석 4프레임의 연기는 지우면 안 돼서 다시 뽑음.
- 작업대 `LOOP_FX`(제자리 반복 포함)·`PROJ_FX`(투사체), 이펙트 카드는 3번째 프레임으로 보여 줌.

## 2026-12-10 (6): 마을 에셋 (에셋 1873장)

- gpt_image_2_6 시트 39장(약 39크레딧, 남은 약 93): 마을 주민 20·동물 7(기본 + 4방향 걷기), 경비병·훈련장 마스터 전투 자세,
  건물 18종 낮·밤(64px, 새 팩 `buildings`), 마을 소품 16, 가로등 켜짐·밀·당근 성장·사계절 나무, 표정 말풍선 16.
  프롬프트: `sources/characters/prompts.md` 맨 아래, `sources/buildings/prompts.md`.
- `tools/draw_town.py`(AI 없음): `tiles/road` 돌길 오토타일 13 + 돌길, `tiles/town` 14장, `backgrounds/village` 낮·저녁·밤.
- `check.py` SIZES에 buildings(64), `pack.py` ANIM_GROUPS에 lamp_light, 갤러리 Buildings 탭·묶음 이름.
- 작업대: `node sync-px.js ../game-assets` 후 `assets.js` PXLAB에 한국어 이름.
- 릴리스 v1.4 배포(12-10, 1873장, ZIP 9개).
- 아직 안 한 것: 건물 문 열림·실내 타일 세트(실내 바닥·벽은 `tiles/town`에 있음), 64px 초상화, 작업대 '마을' 장면.

## 2026-12-12: 전투·던전 보강 (에셋 2130장)

- gpt_image_2_6 시트 14장(14크레딧, 남은 약 78). 프롬프트·처리 옵션 전부 `sources/bosses/prompts.md`.
  새 팩 `bosses`(64px, `<이름>_combat`) 드래곤·리치·킹 슬라임, `portraits`(64px, `<영웅>/<영웅>_{neutral,happy,angry}`) 영웅 9명.
  이펙트: 상태이상 반복 `status_*` 8, 8프레임판 `*_8f` 6(4프레임판은 그대로 둠), 먼지 `footstep_dust`·`landing_dust`·`death_poof`·`dash_trail`.
  `objects/break_*` 4(4단계), `icons/status` 16.
- `tools/draw_combat.py`(AI 없음): `tiles/cave` 오토타일 13, `tiles/lava_anim`·`poison_anim`, `tiles/dungeon` 7장 추가, `objects/decals` 8(그림자는 바둑판 디더),
  `ui/boss_bar` 4·`ui/cooldown` 8, `backgrounds/forest`·`backgrounds/cave` 각 far·mid·near(겹쳐 쓰는 시차 배경).
- `check.py` SIZES에 bosses·portraits(64), `pack.py` ANIM_GROUPS 추가, 모두 애니메이션인 팩은 표지에 묶음 첫 프레임.
  갤러리 `PACK_LABELS`·`GROUP_LABELS`. `tiles/cave`와 `backgrounds/cave`는 묶음 이름이 같아 라벨은 'Cave'.
- 작업대: `node sync-px.js ../game-assets`, `assets.js` 이름·LOOP_FX·PROJ_FX. 브라우저에서 2177장(도트 2130 + 일러스트 47) 확인.
- 릴리스 v1.5 배포(12-12, 2130장, ZIP 11개: 팩 10 + 전체).

## 2026-12-12 (2): 보스 이동·투사체·던전 장치·대화창·효과음 (그림 2252장 + 소리 27)
- AI 시트 8장(약 8크레딧, 상자 시트는 배경이 돌 무늬로 칠해져 나와 배경 없음을 강조해 다시 만듦):
  `sources/bosses/<보스>_walk4.png`(64px 4방향), `sources/effects/fx_projectiles3.png`·`fx_proj_hits.png`, `sources/dungeon/dungeon_props.png`·`chests_keys.png`. 처리 옵션은 `sources/bosses/prompts.md`
- 코드: `tools/draw_combat.py`에 대화창 10장(`ui/dialog`), 새 `tools/sfx.py`(효과음 27, numpy·scipy). `pack.py`가 `sounds/`를 `game-assets-sounds.zip`과 전체 ZIP에 넣음
- `sounds/kenney/`에 작업대(gamefx/sfx)의 Kenney CC0 실제 녹음 12개도 넣음(효과음 ZIP 39개)
- 삐걱(문·상자·레버)은 처음에 무음이 60%라 마찰 펄스 + 나무 공명으로 다시 만듦. earshot로 들어 보면 '8비트·레트로 효과음'으로 판별됨. 사실적인 녹음은 아님(CC0를 지키려고 녹음 없이 합성)


1. 타일 프롬프트 보강: "each tile fills its square edge to edge, no frame or outline",
   경로·아치처럼 경계에 걸리는 무늬는 빼기
2. 생성 → 타일 모드 처리 → 3×3 반복 확인 → 실패한 타일만 다시 생성
3. 깊은 물 색: 팔레트에 맞게 남색(1d2b6e/2f5fd0 쪽)으로 나오도록 프롬프트나 매핑 조정
4. `packs/tiles/`(16px) 추가 → check → pack → 갤러리 탭에 Tiles 이름 추가(`index.html`의 PACK_LABELS)
5. 대화창용 64px 초상화(표정 2~3개), 투사체(화살·마법탄) 따로
6. 새 릴리스(v1.1) 배포, itch.io 갱신

## 2026-12-12 (3): 예고 장판·치명타 숫자·날씨·말하는 초상화·배경음악 (그림 2352장 + 소리 39 + 음악 3)

- `tools/draw_extra.py`(코드 그림 82장): `effects/telegraph_circle|cone`(64×64)·`telegraph_line`(64×16) 8프레임, `alert_mark` 4프레임, `ui/font_crit`(0~9)·`ui/font_heal`(0~9, +)는 기존 `ui/font`와 같은 글자 칸(6~24, 3~27), `ui/words`(MISS·CRIT·BLOCK·HEAL·LEVEL UP, 가로 제각각), `effects/weather_*`(비·눈 32px 이어 붙는 타일, 튐·낙엽·꽃잎·반딧불 16px, 안개 64×32)
- `tools/check.py`에 `GROUP_SIZES`: 팩 기본 크기와 다른 묶음은 여기에 적음(`words`는 크기 검사 없음)
- 초상화 `<이름>_talk`·`<이름>_blink` 18장: `sources/portraits/heroes_*_talk.png`(AI 시트, 열 순서 talk·blink·무표정)를 `tools/talk_align.py`로 원래 시트 자리에 맞추고 process.py로 64px, `tools/talk_paste.py`로 입(9×5)·눈(23×7) 부분만 원래 무표정 위에 붙임. 야만전사는 눈을 수염에서 찾아서 `EYE_Y=24-31`로 다시 함
- `tools/music.py` → `music/{town,dungeon,boss}_loop.wav`(120BPM 8초, 22.05kHz, 넘친 꼬리를 앞으로 감아 이음새 없음). earshot에서 셋 다 칩튠 게임 음악(z 4.3~5.2)으로 들림. 보스곡은 '신나는' 쪽으로도 읽힘(더 어둡게 하려면 단조 화음·반음 하강 리프로)
- pack.py `sounds()`가 `music/*.wav`도 담음 → sounds ZIP 42개

## 2026-12-12 (4): 보스 음악 다시 만듦·효과음 3개·갤러리 소리 미리듣기 (그림 2352장 + 소리 42 + 음악 3)
- `tools/music.py` boss: A단조 → E 프리지안. 16분음표 저음 질주(E↔F 반음), 반음 하강 리프, 마디 첫 박 트라이톤(E+A#) 찌르기. 이음새 차이 0.008. earshot A/B에서 'menacing dark tense boss battle music' z 2.9 → 3.3, 밝기 2.5 → 2.0kHz. town·dungeon은 바이트까지 그대로.
- `tools/sfx.py`: parry(쇳소리, AudioSet Clang 0.40), execute(베기+강타+낮은 쿵+꼬리), fanfare(도미솔 상승+으뜸화음). SOUNDS 끝에 붙여서 앞 27개는 그대로.
- `tools/pack.py`: assets.json에 "sounds"(wav 45개 경로) 추가. `index.html`: 'Sounds & music' 칸에 브라우저 기본 재생기(<audio controls>, preload none, 음악은 loop). 설명 문구 39 → 42개 + 음악 3곡.
- 확인: check.py 문제 0건, pack.py(전체 2397개), http로 열어 재생기 45개·음악 8초 loop 확인. 실제 귀로 들어 보지는 않음(earshot 측정만).

## 알려진 작은 문제

- 농부의 청바지가 회색(팔레트에 탁한 파랑이 없음)
- 사파이어 목걸이가 약간 보라빛
- `process.py --key`는 순수 파이썬이라 2048px 시트에 2분 넘게 걸림
