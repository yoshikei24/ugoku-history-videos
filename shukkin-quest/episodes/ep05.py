"""第5話：給料日前の財布が あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 5
ENEMY = '給料日前の財布'
SUBTITLE = '第5話　給料日前の財布'
INTRO_LABEL = '給料日の 3日前…'
INTRO_POP = 'スカスカ…'
INTRO_POP_T = (1.5, 2.6); INTRO_POP_XY = (200, 252); INTRO_SHAKE = (1.5, 1.8)
LV = 7
DMG, HEAL = 60, 20
CMD2 = 'みないフリ'
ITEM = 'もやし'
MSG = [
    '給料日前の財布が\nあらわれた！',
    'きみは 財布を みないフリ！',
    '…チャリン。',
    'しかし レシートが\nあふれだした！',
    '財布の こうげき！\n「残り 324円」',
    'きみは 60の ダメージを うけた！',
    'きみは もやしを たべた！',
    '安くて えらい！\nHPが 20 かいふく！',
    'きみは まっすぐ かえろうとした！',
    'しかし コンビニに\n吸いこまれた！',
    'きみは「明日は お弁当を\nつくる！」と 決めた！',
    'かいしんの いちげき！！',
    '給料日前の財布を\nたおした！',
    'けいけんち 5 を かくとく！\nやりくりスキルが あがった！',
]
TELOP_APPEAR = '給料日前の財布'
TELOP_ATTACK = '「残り 324円」'
TELOP_ESCAPE = 'ついコンビニへ！！'
NEXT_ENEMY = '昼ごはん後の眠気'
SHARE = '給料日前の人に 送ってね！'
DEFEAT = 'slide'
ATTACK_FX = 'shake'
SFX_INTRO = 'coin'
SFX_ATTACK = 'voice'
MON_POS = (37, 78)
NEAR = (8.6, 9.8, 14)

CAPTION = '【出勤クエスト 第5話】給料日前の財布が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #給料日前'

LEATHER = (150, 92, 52); LEATHER_D = (104, 60, 34); LEATHER_L = (190, 128, 76)


def _moth(d, x, y, up):
    wing = (214, 206, 186)
    if up:
        d.polygon([(x, y), (x - 4, y - 3), (x - 3, y + 1)], fill=wing)
        d.polygon([(x + 1, y), (x + 5, y - 3), (x + 4, y + 1)], fill=wing)
    else:
        d.polygon([(x, y), (x - 4, y + 2), (x - 2, y - 1)], fill=wing)
        d.polygon([(x + 1, y), (x + 5, y + 2), (x + 3, y - 1)], fill=wing)
    d.line((x, y - 1, x + 1, y - 1), fill=C('k')); d.line((x, y, x + 1, y), fill=(120, 110, 90))


# ---------- 敵の絵：口をあけた空っぽの財布 ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 60, 52
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # receipts sticking out the top
    d.rectangle((14 + b, 6, 23 + b, 20), fill=(250, 250, 246)); d.rectangle((26 + b, 2, 34 + b, 20), fill=(250, 250, 246))
    d.rectangle((37 + b, 8, 45 + b, 20), fill=(250, 250, 246))
    for y in (5, 8, 11, 14):
        d.line((28 + b, y, 32 + b, y), fill=(150, 150, 160))
    for y in (10, 13, 16):
        d.line((16 + b, y, 21 + b, y), fill=(150, 150, 160)); d.line((39 + b, y + 1, 43 + b, y + 1), fill=(150, 150, 160))
    d.line((28 + b, 17, 32 + b, 17), fill=C('r'))
    # wallet body (bi-fold, open on top)
    top = 16 if mouth_open else 18
    d.rectangle((6 + b, top, 54 + b, 46), fill=LEATHER)
    d.rectangle((6 + b, top, 54 + b, top + 3), fill=LEATHER_D)
    d.rectangle((6 + b, 44, 54 + b, 46), fill=LEATHER_D)
    for x in range(8, 54, 3):
        d.point((x + b, top + 5), fill=LEATHER_L); d.point((x + b, 42), fill=LEATHER_L)
    # card slots on the left
    d.rectangle((9 + b, 26, 17 + b, 30), fill=LEATHER_D)
    # clasp tab
    d.rectangle((47 + b, 26, 56 + b, 34), fill=LEATHER_D); d.ellipse((50 + b, 28, 54 + b, 32), fill=C('y'))
    # face: sad droopy eyes
    d.rectangle((19 + b, 26, 25 + b, 31), fill=C('w')); d.rectangle((33 + b, 26, 39 + b, 31), fill=C('w'))
    d.rectangle((21 + b, 28, 23 + b, 31), fill=C('k')); d.rectangle((35 + b, 28, 37 + b, 31), fill=C('k'))
    d.line((18 + b, 24, 25 + b, 26), fill=C('k')); d.line((40 + b, 24, 33 + b, 26), fill=C('k'))
    # mouth: wide open shows empty dark inside
    if mouth_open:
        d.rectangle((20 + b, 34, 39 + b, 41), fill=(30, 18, 24))
        d.line((22 + b, 39, 37 + b, 39), fill=(90, 40, 50))
    else:
        d.line((22 + b, 37, 37 + b, 37), fill=C('k')); d.line((22 + b, 37, 20 + b, 39), fill=C('k'))
        d.line((37 + b, 37, 39 + b, 39), fill=C('k'))
    # tiny legs
    d.rectangle((14 + b, 47, 18 + b, 50), fill=LEATHER_D); d.rectangle((42 + b, 47, 46 + b, 50), fill=LEATHER_D)
    # one lonely coin + moth
    d.ellipse((0, 36, 5, 41), fill=C('y'), outline=C('Y'))
    im = outline_img(im)
    d = ImageDraw.Draw(im)
    _moth(d, 53, 6, ring >= 0)
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _room(a):
    a[:] = (44, 40, 66)
    for y in range(40, 170): a[y] = (196, 186, 170)
    # night window
    a[52:92, 84:126] = (110, 96, 84)
    a[54:90, 86:124] = (30, 34, 78)
    a[54:90, 104:106] = (110, 96, 84)
    for (yy, xx) in [(60, 90), (66, 114), (76, 96), (58, 120), (82, 110)]:
        a[yy, xx] = (250, 240, 180)
    a[170:200] = (150, 112, 84)
    for x in range(0, WW, 16): a[170:200, x] = (120, 88, 64)
    return a


# ---------- 最初の場面：給料日の3日前、財布をひらくと… ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _room(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # calendar with payday circled
    d.rectangle((12, 50, 52, 86), fill=(250, 250, 250), outline=C('k')); d.rectangle((12, 50, 52, 56), fill=C('u'))
    d.text((24, 71), '22', font=font(11), fill=C('k'), anchor='mm')
    d.text((42, 71), '25', font=font(11), fill=C('r'), anchor='mm')
    d.ellipse((34, 63, 50, 79), outline=C('r'))
    d.line((14, 80, 50, 80), fill=(200, 200, 200))
    # low table
    d.rectangle((50, 150, 126, 156), fill=(170, 120, 80), outline=(34, 24, 32))
    d.rectangle((54, 156, 58, 172), fill=(120, 84, 54)); d.rectangle((118, 156, 122, 172), fill=(120, 84, 54))
    im.alpha_composite(HERO, (52, 136))
    # open wallet on the table (inside showing, empty)
    wx, wy = 84, 140
    d.rectangle((wx, wy, wx + 30, wy + 9), fill=LEATHER, outline=C('k'))
    d.rectangle((wx + 2, wy + 2, wx + 13, wy + 7), fill=(60, 34, 24))
    d.rectangle((wx + 17, wy + 2, wx + 28, wy + 7), fill=(60, 34, 24))
    d.line((wx + 15, wy, wx + 15, wy + 9), fill=LEATHER_D)
    d.ellipse((wx + 20, wy + 3, wx + 23, wy + 6), fill=C('y'))
    # moth flutters out
    if t > 1.5:
        v = min(1.0, (t - 1.5) / 1.1)
        mx = wx + 15 + int(math.sin(v * 7) * 6); my = wy - 4 - int(v * 34)
        _moth(d, mx, my, int(t * 10) % 2 == 0)
    return im


# ---------- バトル背景：夜の帰り道と、明るいお店 ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(36 + 30 * tt), int(34 + 20 * tt), int(80 + 10 * tt))
    # houses silhouette (left)
    a[90:118, 2:30] = (40, 36, 60); a[84:90, 6:26] = (40, 36, 60)
    a[96:102, 8:13] = (240, 210, 120); a[96:102, 19:24] = (240, 210, 120)
    # glowing shop (right): the temptation
    a[70:118, 102:135] = (230, 236, 240)
    a[64:72, 100:135] = (70, 170, 110)
    a[78:110, 106:131] = (255, 250, 220)
    for yy in (86, 96):
        a[yy:yy + 2, 106:131] = (170, 150, 120)
        for xx in range(108, 130, 4): a[yy - 4:yy, xx:xx + 2] = [(226, 72, 62), (86, 140, 224), (252, 214, 84)][xx % 3]
    # road
    a[118:131] = (70, 70, 84); a[118] = (110, 110, 124)
    for x in range(4, WW, 18): a[124:126, x:x + 8] = (200, 200, 200)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    # moon & street lamp
    d.ellipse((40, 52, 50, 62), fill=(250, 240, 190))
    d.line((34, 118, 34, 80), fill=(110, 110, 124), width=2); d.rectangle((31, 76, 38, 80), fill=(255, 240, 170))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：もやし ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.polygon([(x + 1, y), (x + 13, y), (x + 15, y + 12), (x - 1, y + 12)], fill=(200, 228, 240), outline=C('k'))
    for i in range(5):
        xx = x + 2 + i * 3
        d.line((xx, y + 3, xx + 1, y + 10), fill=(250, 250, 236))
        d.point((xx, y + 2), fill=(240, 220, 100))
    d.rectangle((x + 4, y - 2, x + 10, y), fill=(86, 160, 90), outline=C('k'))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (18, -4), (-4, 14), (18, 14)]: d.point((x + dx, y + dy), fill=(255, 240, 150))
