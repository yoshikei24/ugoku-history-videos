"""第7話：未読メール999件が あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 7
ENEMY = '未読メール999件'
SUBTITLE = '第7話　未読メール999件'
INTRO_LABEL = '朝9時 ログイン…'
INTRO_POP = 'ピコン♪'
INTRO_POP_T = (1.4, 2.6); INTRO_POP_XY = (200, 200); INTRO_SHAKE = (1.5, 1.8)
LV = 9
DMG, HEAL = 60, 20
CMD2 = '返信する'
ITEM = 'おにぎり'
MSG = [
    '未読メール999件が\nあらわれた！',
    'きみは 1件ずつ 返信した！',
    '…カタカタ。',
    'しかし 返信の 返信が\nとどいた！',
    'メールの こうげき！\n「Re:Re:Re:」',
    'きみは 60の\nダメージを うけた！',
    'きみは おにぎりを\nほおばった！',
    'お米パワー！\nHPが 20 かいふく！',
    'きみは メールから\nにげだした！',
    'しかし 開いたら\nさらに 増えた！',
    'きみは 全部\n「既読にする」を 押した！',
    'かいしんの いちげき！！',
    '未読メール999件を\nたおした！',
    'けいけんち 7 を かくとく！\nしょりスキルが あがった！',
]
TELOP_APPEAR = '未読メール999件'
TELOP_ATTACK = '「Re:Re:Re:」'
TELOP_ESCAPE = '開いたら 増えた！！'
NEXT_ENEMY = 'プリンターの紙詰まり'
SHARE = 'メールが多い人に 送ってね！'
DEFEAT = 'dissolve'
ATTACK_FX = 'shake'
SFX_INTRO = 'office'
SFX_ATTACK = 'ring'
MON_POS = (36, 78)
NEAR = (8.6, 9.8, 14)

CAPTION = '【出勤クエスト 第7話】未読メール999件が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #メールあるある'

ENV = (248, 240, 214); ENV_D = (214, 196, 156); FLAP = (232, 216, 176)
BADGE = (226, 52, 52)


def _mini_mail(d, x, y, col=ENV):
    d.rectangle((x, y, x + 8, y + 5), fill=col, outline=C('k'))
    d.line((x, y, x + 4, y + 3), fill=C('k')); d.line((x + 4, y + 3, x + 8, y), fill=C('k'))


# ---------- 敵の絵：ふくれあがった封筒モンスター（赤い999のバッジつき） ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 64, 54
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # stacked envelopes behind (the pile)
    d.rectangle((8 + b, 14, 54 + b, 46), fill=ENV_D)
    d.rectangle((5 + b, 17, 51 + b, 49), fill=(236, 226, 196))
    # main envelope body
    d.rectangle((3 + b, 20, 55 + b, 52), fill=ENV)
    # flap (V) = angry brow
    d.polygon([(3 + b, 20), (55 + b, 20), (29 + b, 36)], fill=FLAP)
    d.line((3 + b, 20, 29 + b, 36), fill=C('k')); d.line((29 + b, 36, 55 + b, 20), fill=C('k'))
    # eyes under the flap edges
    for ex, sgn in ((15, 1), (37, -1)):
        d.rectangle((ex + b, 31, ex + 6 + b, 37), fill=C('w'), outline=C('k'))
        d.rectangle((ex + 2 + b, 33, ex + 4 + b, 36), fill=C('k'))
    # mouth
    if mouth_open:
        d.rectangle((20 + b, 41, 38 + b, 49), fill=(60, 24, 40))
        for x in range(20, 38, 4): d.polygon([(x + b, 41), (x + 3 + b, 41), (x + 1 + b, 43)], fill=C('w'))
        d.rectangle((24 + b, 46, 34 + b, 49), fill=(226, 100, 120))
    else:
        d.rectangle((21 + b, 43, 37 + b, 45), fill=C('k'))
        for x in range(21, 37, 4): d.point((x + 1 + b, 43), fill=C('w'))
    # little arms waving more letters
    d.line((3 + b, 36, 0, 30), fill=C('k'), width=2)
    d.line((55 + b, 36, 60, 32), fill=C('k'), width=2)
    im = outline_img(im)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    # red notification badge 999
    d.ellipse((38 + b, 0, 63, 17), fill=BADGE, outline=C('k'))
    d.text((51 + b // 2, 9), '999', font=font(9), fill=C('w'), anchor='mm')
    # small letters flying out
    _mini_mail(d, 0, 6 + (ring % 2)); _mini_mail(d, 14, 0)
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _office(a):
    a[:] = (52, 58, 82)
    for y in range(40, 168):
        tt = (y - 40) / 128; a[y] = (int(214 - 14 * tt), int(222 - 14 * tt), int(232 - 10 * tt))
    # morning window (pale sky)
    a[50:100, 6:52] = (150, 156, 170)
    a[52:98, 8:50] = (200, 228, 250)
    a[52:98, 28:30] = (150, 156, 170)
    # blinds
    for y in range(54, 70, 3): a[y, 8:50] = (232, 236, 242)
    a[168:200] = (96, 104, 128)
    for x in range(0, WW, 10): a[168:200, x] = (84, 92, 116)
    return a


# ---------- 最初の場面：朝9時、パソコンをつけるとメールがどんどん増える ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _office(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # wall clock 9:00
    d.ellipse((96, 50, 120, 74), fill=(250, 250, 250), outline=C('k'))
    d.line((108, 62, 108, 53), fill=C('k')); d.line((108, 62, 100, 62), fill=C('r'))
    # desk
    d.rectangle((14, 150, 124, 156), fill=(160, 124, 92), outline=(34, 24, 32))
    d.rectangle((18, 156, 22, 186), fill=(116, 86, 60)); d.rectangle((116, 156, 120, 186), fill=(116, 86, 60))
    # big monitor (kept below the label)
    d.rectangle((62, 114, 118, 146), fill=(44, 46, 58), outline=C('k'))
    d.rectangle((65, 117, 115, 143), fill=(236, 242, 250))
    d.rectangle((86, 146, 94, 150), fill=(44, 46, 58))
    # mail app: top bar + list lines
    d.rectangle((65, 117, 115, 124), fill=C('u'))
    for k in range(3):
        y = 127 + k * 5
        d.rectangle((68, y, 72, y + 3), fill=ENV, outline=C('k'))
        d.line((75, y + 1, 104 - (k % 2) * 8, y + 1), fill=C('M'))
    # counter badge inside the top bar: rises after login
    if t < 1.4: n = 3
    else: n = min(999, int(3 + (t - 1.4) ** 2 * 900))
    s = str(n)
    bw = 6 + 5 * len(s)
    d.rectangle((114 - bw, 117, 114, 124), fill=BADGE)
    d.text((114 - bw // 2, 121), s, font=font(9), fill=C('w'), anchor='mm')
    # keyboard + coffee
    d.rectangle((66, 147, 84, 149), fill=(200, 200, 210), outline=C('k'))
    d.rectangle((100, 142, 108, 150), fill=(250, 250, 250), outline=C('k'))
    im.alpha_composite(HERO, (34, 136))
    d = ImageDraw.Draw(im)
    # flying envelopes after 1.4s
    if t > 1.4:
        for k in range(5):
            v = ((t - 1.4) * 0.9 + k * 0.2) % 1.0
            _mini_mail(d, 90 + int(v * 24) - k * 6, 112 - int(v * 50) + k * 2)
    return im


# ---------- バトル背景：朝のオフィス（受信トレイの大きな画面） ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(200 - 20 * tt), int(212 - 20 * tt), int(230 - 16 * tt))
    # window left
    a[52:86, 4:36] = (150, 156, 170); a[54:84, 6:34] = (200, 228, 250); a[54:84, 19:21] = (150, 156, 170)
    for y in range(56, 66, 3): a[y, 6:34] = (232, 236, 242)
    # wall screen right: inbox
    a[52:90, 106:128] = (44, 46, 58); a[54:88, 108:126] = (236, 242, 250); a[54:58, 108:126] = (86, 140, 224)
    # desk row
    a[106:112, 0:WW] = (160, 124, 92)
    # floor
    a[118:131] = (110, 118, 146); a[118] = (130, 138, 166)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    for k in range(4):
        y = 61 + k * 6
        d.rectangle((110, y, 114, y + 3), fill=ENV, outline=C('k'))
        d.line((116, y + 1, 124 - (k % 2) * 3, y + 1), fill=C('M'))
    d.rectangle((120, 50, 127, 56), fill=BADGE)
    # paper stacks on the back desks
    for x in (42, 90):
        for k in range(3): d.rectangle((x, 100 - k * 2, x + 10, 101 - k * 2), fill=(246, 246, 240), outline=(170, 170, 170))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：おにぎり ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.polygon([(x + 8, y - 2), (x + 17, y + 11), (x - 1, y + 11)], fill=(250, 250, 246), outline=C('k'))
    d.rectangle((x + 4, y + 6, x + 12, y + 11), fill=(40, 60, 46), outline=C('k'))
    d.point((x + 8, y + 2), fill=(226, 72, 62))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (20, -4), (-4, 14), (20, 14)]: d.point((x + dx, y + dy), fill=(255, 240, 150))
