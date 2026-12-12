"""처리된 talk/blink 64px에서 입·눈 부분만 원본 neutral 위에 붙인다.
사용: python talkpaste.py <packs 폴더> <a_talk 폴더> <a_blink 폴더> <영웅,...> <미리보기.png>"""
import sys
import numpy as np
from PIL import Image

packs, dtalk, dblink, heroes, prev = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','), sys.argv[5]
import os
EYE_Y = os.environ.get('EYE_Y', '').split('-') if os.environ.get('EYE_Y') else None   # 눈을 엉뚱한 데서 찾을 때 세로 범위 지정(예: 24-32)
WIN = {'blink': (23, 7), 'talk': (9, 5)}   # 두 눈 먼저 찾고, 입은 눈 바로 아래에서 (가로, 세로)

def load(p):
    return np.array(Image.open(p).convert('RGBA')).astype(np.int32)

tiles = []
for h in heroes:
    base = load(f'{packs}/portraits/{h}/{h}_neutral.png')
    row = [base]
    eye = None
    for kind, d in (('blink', dblink), ('talk', dtalk)):
        new = load(f'{d}/{h}_neutral.png')
        strong = (np.abs(new - base).sum(2) > 90).astype(np.int32)
        w, hh = WIN[kind]
        best, at = -1, (0, 0)
        ys = (range(int(EYE_Y[0]), int(EYE_Y[1])) if EYE_Y else range(10, 64 - hh)) if kind == 'blink' else range(eye[1] + 7, min(64 - hh, eye[1] + 17))
        xs = range(4, 60 - w) if kind == 'blink' else range(eye[0] + 2, eye[0] + 23 - w - 1)
        for y in ys:
            for x in xs:
                s = strong[y:y + hh, x:x + w].sum()
                if s > best:
                    best, at = s, (x, y)
        x, y = at
        if kind == 'blink':
            eye = at
        out = base.copy()
        out[y:y + hh, x:x + w] = new[y:y + hh, x:x + w]
        Image.fromarray(out.astype(np.uint8)).save(f'{packs}/portraits/{h}/{h}_{kind}.png')
        print(h, kind, 'box', x, y, w, hh, 'strong px', best)
        row.append(out)
    tiles.append([row[0], row[2], row[1]])
k = 4
sheet = Image.new('RGBA', (3 * 64 * k, len(tiles) * 64 * k), (40, 44, 56, 255))
for j, row in enumerate(tiles):
    for i, t in enumerate(row):
        sheet.alpha_composite(Image.fromarray(t.astype(np.uint8)).resize((64 * k, 64 * k), Image.NEAREST), (i * 64 * k, j * 64 * k))
sheet.save(prev)
