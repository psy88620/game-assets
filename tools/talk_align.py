"""talk/blink 시트(불투명 RGB)를 원래 초상화 시트의 알파로 오려, 원본과 같은 자리·배율로 처리할 수 있게 만든다.
사용: python talkfix.py <원본 시트 RGBA> <talk 시트 RGB> <출력 폴더>
출력: sheet_talk.png, sheet_blink.png (원본 시트의 1열만 talk/blink로 바꾼 것)"""
import sys
import numpy as np
from PIL import Image

orig = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(np.int32)
new = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(np.int32)
out = sys.argv[3]
S = orig.shape[0] // 3

def best_shift(ref, alpha, cand):
    """ref 알파 안쪽에서 cand를 (dx,dy)만큼 옮겼을 때 색 차이가 가장 작은 이동."""
    m = alpha > 128
    best = (1e18, 0, 0)
    for dy in range(-24, 25, 2):
        for dx in range(-24, 25, 2):
            sh = np.roll(np.roll(cand, dy, 0), dx, 1)
            d = np.abs(sh - ref[:, :, :3])[m].sum()
            if d < best[0]:
                best = (d, dx, dy)
    _, bx, by = best
    for dy in range(by - 1, by + 2):
        for dx in range(bx - 1, bx + 2):
            sh = np.roll(np.roll(cand, dy, 0), dx, 1)
            d = np.abs(sh - ref[:, :, :3])[m].sum()
            if d < best[0]:
                best = (d, dx, dy)
    return best[1], best[2]

for col, name in ((0, 'talk'), (1, 'blink')):
    sheet = orig.copy()
    for r in range(3):
        ys, xs = slice(r * S, (r + 1) * S), slice(0, S)
        ref = orig[ys, xs]
        cand = new[ys, col * S:(col + 1) * S]
        dx, dy = best_shift(ref, ref[:, :, 3], cand)
        sh = np.roll(np.roll(cand, dy, 0), dx, 1)
        sheet[ys, xs, :3] = sh
        print(name, r, 'shift', dx, dy)
    Image.fromarray(sheet.astype(np.uint8)).save(f'{out}/sheet_{name}.png')
