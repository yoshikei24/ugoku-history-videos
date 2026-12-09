import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BW_, BH_ = 270, 480
WW, WH = 135, 240
GROUND = 165
SCALE = 4
FPS = 30
D = os.path.dirname(os.path.abspath(__file__))
_fc = {}
def _font_path(w):
    import glob, subprocess
    p = f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc'
    if os.path.exists(p): return p
    c = glob.glob(f'/usr/share/fonts/**/NotoSansCJK*{w}*', recursive=True) or glob.glob('/usr/share/fonts/**/NotoSansCJK*', recursive=True)
    if c: return c[0]
    out = subprocess.run(['fc-list', ':lang=ja', 'file'], capture_output=True, text=True).stdout.split(':')[0].strip()
    return out

def font(sz, w='Black'):
    k = (sz, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(_font_path(w), sz, index=0)
    return _fc[k]

P = {
    'k': (34, 24, 32), 'w': (248, 244, 232), 's': (244, 196, 156), 'S': (210, 146, 112),
    'g': (88, 178, 96), 'G': (44, 112, 64), 'b': (164, 104, 60), 'B': (110, 66, 38),
    'l': (238, 190, 120), 'L': (204, 146, 84), 'D': (146, 92, 50), 'E': (104, 62, 34),
    'n': (118, 80, 48), 'N': (74, 48, 30), 'r': (226, 72, 62), 'R': (160, 40, 40),
    'y': (252, 214, 84), 'Y': (220, 160, 40), 'u': (86, 140, 224), 'U': (48, 78, 150),
    'c': (170, 226, 246), 'm': (190, 194, 204), 'M': (112, 118, 134), 'p': (74, 84, 128), 'o': (240, 140, 60),
}
def C(ch): return P[ch]

def sprite(rows, outline=True):
    h = len(rows); w = max(len(r) for r in rows)
    pad = 1 if outline else 0
    a = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': a[y + pad, x + pad, :3] = C(ch); a[y + pad, x + pad, 3] = 255
    if outline:
        al = a[..., 3] > 0
        nb = np.zeros_like(al)
        nb[1:] |= al[:-1]; nb[:-1] |= al[1:]; nb[:, 1:] |= al[:, :-1]; nb[:, :-1] |= al[:, 1:]
        o = nb & ~al
        a[o, :3] = C('k'); a[o, 3] = 255
    return Image.fromarray(a, 'RGBA')

def outline_img(im):
    a = np.array(im)
    al = a[..., 3] > 0
    nb = np.zeros_like(al)
    nb[1:] |= al[:-1]; nb[:-1] |= al[1:]; nb[:, 1:] |= al[:, :-1]; nb[:, :-1] |= al[:, 1:]
    o = nb & ~al
    a[o, :3] = C('k'); a[o, 3] = 255
    return Image.fromarray(a, 'RGBA')

# ---------- character (original: tiny carpenter with green bandana) ----------
HEAD = ["...GGGGGG...", "..GggggggG..", "..GggggggGgg", "..ssssssss.g", "..sksssskss.", "..ssssssss..", "..sSSssSSs..", "...ssssss..."]
BODY = ["..bbbbbbbb..", ".sbbwwwwbbs.", ".sbbbbbbbbs.", "..bbbbbbbb..", "..pppppppp.."]
CURSOR = sprite(["w....", "ww...", "www..", "wwww.", "wwwww", "ww.w.", "w..ww"])
HEART = sprite([".rr.rr.", "rrrrrrr", "rwrrrrr", ".rrrrr.", "..rrr..", "...r..."])
STAR0 = sprite(["..M..", ".MMM.", "MMMMM", ".MMM.", "M...M"])
STAR = sprite(["..y..", ".yyy.", "yyyyy", ".yYy.", "y...y"])
def box(d, x0, y0, x1, y1, fill=(28, 36, 82), border=(248, 244, 232)):
    d.rectangle((x0, y0, x1, y1), fill=fill)
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), outline=border)
    d.rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), outline=(110, 120, 170))

def text(d, x, y, s, sz=14, col=(248, 244, 232), anchor='la', w='Black', shadow=True):
    d.fontmode = '1'
    if shadow: d.text((x + 1, y + 1), s, font=font(sz, w), fill=(20, 16, 30), anchor=anchor)
    d.text((x, y), s, font=font(sz, w), fill=col, anchor=anchor)

def dialog(d, s, t_in, t):
    """typewriter dialogue box"""
    n = int((t - t_in) * 22)
    if n <= 0: return
    box(d, 8, 362, 262, 418)
    lines = s.split('\n')
    k = n
    for i, ln in enumerate(lines):
        if k <= 0: break
        text(d, 18, 372 + i * 20, ln[:k]); k -= len(ln)
    if n > len(s.replace('\n', '')) and int(t * 3) % 2 == 0:
        d.polygon([(246, 406), (254, 406), (250, 411)], fill=(248, 244, 232))

def title_bar(d, t, step=None):
    box(d, 30, 34, 240, 58, fill=(110, 66, 38))
    text(d, 135, 46, '木からなんでも作る  Part1', 12, anchor='mm')
    if step:
        n, name = step
        box(d, 10, 68, 260, 92, fill=(28, 36, 82))
        text(d, 18, 80, f'STEP{n}', 12, col=(252, 214, 84), anchor='lm')
        text(d, 150, 80, name, 14, anchor='mm')

def bar(d, x, y, w, prog, label=''):
    d.rectangle((x - 1, y - 1, x + w + 1, y + 6), fill=(20, 16, 30))
    d.rectangle((x, y, x + int(w * prog), y + 5), fill=(120, 220, 100))
    if label: text(d, x + w // 2, y - 8, label, 12, anchor='mm')

def pop_txt(d, x, y, s, sz=16, col=(252, 214, 84)):
    d.fontmode = '1'
    f = font(sz)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy: d.text((x + dx, y + dy), s, font=f, fill=(34, 24, 32), anchor='mm')
    d.text((x, y), s, font=f, fill=col, anchor='mm')

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def clamp(x, a=0, b=1): return min(max(x, a), b)

# 主人公（きみ＝会社員）
HERO = sprite(["....kkkkkk....", "...kkkkkkkk...", "...kkkkkkkkk..", "...ssssssssk..", "...skssssks...", "...ssssssss...", "....sSSSSs....",
               "....ssssss....", "..UUUwrrwUUU..", ".sUUUwrrwUUUs.", ".sUUUUrrUUUUs.", "..UUUUrrUUUU..", "..UUUUUUUUUU..", "..pppp..pppp..", "..kkkk..kkkk.."])
WW, WH = 135, 240
