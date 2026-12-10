# Game Assets — 무료 도트 게임 에셋

누구나 자유롭게 쓸 수 있는 **CC0(퍼블릭 도메인)** 도트 에셋 모음입니다.
상업용 게임을 포함해 어디에 써도 되고, 출처 표기도 필요 없습니다.

**갤러리에서 둘러보고 하나씩 받기: https://psy88620.github.io/game-assets/**

**크게 보기·방향별 재생·2/4배 시트·엔진 설정: [게임 연출 작업대의 에셋 화면](https://psy88620.github.io/gamefx-workbench/#assets)**

> **AI 생성 표시**: 아이콘·캐릭터는 AI 이미지 생성(Higgsfield, GPT Image 2.6)으로 그린 뒤
> 아래 도구로 픽셀 격자와 팔레트를 다시 맞춘 것입니다. 던전 타일·훈련용 소품·열린 상자·성 배경은
> AI 없이 `tools/draw.py`가, UI 창·버튼·막대·숫자 글꼴과 풀·물가 오토타일은 `tools/draw_ui.py`가 팔레트 번호로 한 칸씩 찍은 것입니다.

![icons](packs/icons/_preview.png)

![characters](packs/characters/_preview.png) ![walk](packs/characters/knight_walk/_walk.gif)

## 규격

| 팩 | 크기 | 상태 |
|---|---|---|
| `packs/icons` 아이템 아이콘 | 32×32 | **97개** (기본·방어구·마법·음식·재료·도구 96 + 열린 상자) + **움직이는 아이템 4종 × 4프레임** (동전 회전·보석 반짝임·상자 열기·물약 보글보글) |
| `packs/characters` 캐릭터·몬스터 | 32×32 | **27종** (영웅·주민 9, 몬스터 18) + **27종 모두 4방향 걷기**(`<이름>_walk4/`, 아래·왼쪽·오른쪽·위 × 4프레임) + **27종 모두 전투 자세**(`<이름>_combat/`, 대기·공격·피격·쓰러짐 × 4프레임, 오른쪽을 봄) + 기사 걷기·공격 4프레임(옆모습) + 허수아비 4자세 |
| `packs/effects` 이펙트 | 32×32 | **12종 × 4프레임**: 베기·타격 불꽃·폭발·연기·회복·레벨 업·충격파·낙뢰(한 번 재생), 화염구·얼음 조각·번개 구슬·마법 구슬(반복, 오른쪽 방향) |
| `packs/objects` 사물 | 32×32 | **장식·지형 16종** (나무 2, 덤불 2, 바위 2, 그루터기, 통, 상자, 항아리, 표지판, 울타리, 문, 우물, 횃불, 게시판) + **움직이는 사물 4종 × 4프레임** (횃불·모닥불·문 열기·깃발) |
| `packs/tiles` 타일 | 16×16 | **던전 6종** (바닥·벽·통로·물·가시·화로) + **풀·흙 오토타일 13장 + 흙**(`grass/`), **물가 오토타일 13장**(`shore/`), **출렁이는 물 4프레임**(`water_anim/`). 오토타일 이름: `c` 가운데, `n/s/e/w` 변, `nw/ne/sw/se` 바깥 모서리, `in_*` 안쪽 모서리 |
| `packs/backgrounds` 배경 | 440×225 | **성벽 밤** 1장 (2배로 800×450 화면 + 좌우 여유, 땅선 180행) |
| `packs/ui` UI | 32×32 | **HUD 16종** (하트 3단계, 마나 별 2, 방어·공격·속도, 커서 2, 확인·취소, 말풍선 2, 왕관, 모래시계) + **창 3종**(9분할, 테두리 8px) + **버튼 4상태**(9분할, 테두리 6px) + **막대 6장**(테두리·빈칸·빨강·파랑·초록·금색 채움, 같은 자리에 겹쳐 그림, 가로로 늘릴 땐 양끝 4px 고정) + **숫자 글꼴 16자**(0~9, + - % / x :) |

- 모든 PNG는 완전 투명 배경(반투명 픽셀 없음)입니다.
- 모든 색은 공통 32색 팔레트 [`palette.hex`](palette.hex)에서만 씁니다. 팩을 섞어 써도 어울립니다.

![palette](palette.png)

## 직접 만들기

```bash
pip install pillow
# 격자 시트(투명 배경) → 32px 에셋 + _preview.png
python tools/process.py SHEET.png packs/icons/weapons --grid 4x4 --size 32 --names sword,shield,...
# 규칙 검사(크기·투명도·팔레트)
python tools/check.py
# 코드로 찍는 도트(타일·소품·배경) 다시 만들기
python tools/draw.py
```

각 팩 폴더의 `prompts.md`에 생성에 쓴 프롬프트가 있어 같은 그림체로 더 만들 수 있습니다.
원본 시트는 `sources/`에 있습니다.
캐릭터는 `--uniform --anchor bottom --method mode` 옵션으로 처리합니다(`sources/characters/prompts.md`).

## 내려받기

[Releases](https://github.com/psy88620/game-assets/releases)에서 팩별 ZIP을 받을 수 있습니다. 배포 파일은 `python tools/pack.py`로 만듭니다.

## 라이선스

[CC0 1.0](LICENSE) — 에셋과 도구 코드 모두.
