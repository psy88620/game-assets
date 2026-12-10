# 작업 인계 (2026-12-10)

다음에 이어서 작업할 때 이 문서부터 읽는다.

## 현재 상태

| 단계 | 내용 | 상태 |
|---|---|---|
| 0 | 스타일 기준·32색 팔레트(`palette.hex`)·처리 도구 | 완료 |
| 1 | 아이콘 32px 96개 (`packs/icons/` 6분류 × 16) | 완료, v1.0 배포 |
| 2 | 캐릭터 32px 27종 + 기사 걷기 4프레임 (`packs/characters/`) | 완료, v1.0 배포 |
| 3 | 타일 16px | 던전 6종 완료(코드로 찍음, `tools/draw.py`). AI 지형 타일은 시험 1장만 함 (아래) |
| 4 | UI(버튼·창·체력바 등) | 시작 전 |

- 저장소: https://github.com/psy88620/game-assets
- 갤러리: https://psy88620.github.io/game-assets/ (`index.html`이 `assets.json`을 읽음)
- 릴리스: v1.0 (전체·아이콘·캐릭터 ZIP)
- itch.io: 소개 문구는 준비됨(`dist/itch-page.md`, git 제외). 업로드는 직접 해야 함.

## 2026-12-10: gamefx-workbench 연동

- 작업대(https://github.com/psy88620/gamefx-workbench)가 이 저장소의 `packs/`를 통째로 복사해 '도트' 그림체와 에셋 탭에 씀.
  여기서 그림을 바꾸면 작업대 폴더에서 `node sync-px.js ../game-assets`를 돌리고 작업대도 커밋·공개.
- `tools/draw.py`(AI 없이 팔레트 번호로 찍음): `tiles/dungeon` 6종, `characters/props` 허수아비 4자세,
  `icons/extras/chest_open`(treasure_chest 뚜껑을 들어 올림), `backgrounds/castle/castle_night`(440×225).
- `check.py`: `backgrounds` 팩(크기 자유) 추가, Pillow 버전에 따라 `get_flattened_data`/`getdata` 둘 다 됨.
- `pack.py`: 64px보다 큰 팩(배경)은 격자 표지를 만들지 않음. README.txt에 코드로 찍은 그림 표시.
- 갤러리: Tiles·Backgrounds 탭, 정사각형이 아닌 그림은 비율 유지·실제 크기 표시.
- **남은 것: 기사 공격 4자세(옆모습)**. 프롬프트는 `sources/characters/prompts.md` 맨 아래. 크레딧 0.73이라 못 만듦
  (gpt_image_2_6 시트 1장 0.75). 충전하거나 Seedream 무제한으로 만들면 → process.py → `packs/characters/knight_attack/`
  → 작업대 `px.js`의 `PX_SRC`에 kn0~kn3, `PX_SCENES`에 'arena' 추가.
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

## 다음에 할 일

1. 타일 프롬프트 보강: "each tile fills its square edge to edge, no frame or outline",
   경로·아치처럼 경계에 걸리는 무늬는 빼기
2. 생성 → 타일 모드 처리 → 3×3 반복 확인 → 실패한 타일만 다시 생성
3. 깊은 물 색: 팔레트에 맞게 남색(1d2b6e/2f5fd0 쪽)으로 나오도록 프롬프트나 매핑 조정
4. `packs/tiles/`(16px) 추가 → check → pack → 갤러리 탭에 Tiles 이름 추가(`index.html`의 PACK_LABELS)
5. 4단계 UI 팩
6. 새 릴리스(v1.1) 배포, itch.io 갱신

## 알려진 작은 문제

- 농부의 청바지가 회색(팔레트에 탁한 파랑이 없음)
- 사파이어 목걸이가 약간 보라빛
- `process.py --key`는 순수 파이썬이라 2048px 시트에 2분 넘게 걸림
