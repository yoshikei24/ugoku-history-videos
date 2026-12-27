"""第8話：プリンターの紙詰まりが あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 8
ENEMY = 'プリンターの紙詰まり'
SUBTITLE = '第8話　プリンターの紙詰まり'
INTRO_LABEL = '会議の5分前…'
INTRO_POP = 'ガガガッ！'
INTRO_POP_T = (1.4, 2.6); INTRO_POP_XY = (190, 196); INTRO_SHAKE = (1.4, 1.8)
LV = 10
DMG, HEAL = 65, 20
CMD2 = '連打する'
ITEM = 'のどあめ'
MSG = [
    'プリンターの紙詰まりが\nあらわれた！',
    'きみは 印刷ボタンを\n連打した！',
    '…ガガガ。',
    'しかし 紙が もっと\n奥に すいこまれた！',
    'プリンターの こうげき！\n「ピーッ ピーッ」',
    'きみは 65の\nダメージを うけた！',
    'きみは のどあめを\nなめた！',
    'スーッと すっきり！\nHPが 20 かいふく！',
    'きみは プリンターから\nにげだした！',
    'しかし 後の人が\nもっと 詰まらせた！',
    'きみは ふたを\n全部 開けた！',
    'かいしんの いちげき！！',
    'プリンターの紙詰まりを\nたおした！',
    'けいけんち 8 を かくとく！\n機械スキルが あがった！',
]
TELOP_APPEAR = 'プリンターの紙詰まり'
TELOP_ATTACK = '「ピーッ ピーッ」'
TELOP_ESCAPE = 'もっと 詰まった！！'
NEXT_ENEMY = '飲み会の二次会'
SHARE = 'コピーする人に 送ってね！'
DEFEAT = 'dissolve'
ATTACK_FX = 'shake'
SFX_INTRO = 'office'
SFX_ATTACK = 'ring'
MON_POS = (36, 76)
NEAR = (8.6, 9.8, 12)

CAPTION = '【出勤クエスト 第8話】プリンターの紙詰まりが あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #紙詰まり'

BODY = (232, 232, 226); BODY_D = (184, 186, 186); PANEL = (70, 76, 92)
PAPER = (252, 252, 248); PAPER_D = (214, 214, 206); LAMP = (240, 50, 40)


def _crumple(d, pts):
    d.polygon(pts, fill=PAPER, outline=C('k'))


# ---------- 敵の絵：紙をくわえて怒るプリンターモンスター ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 62, 56
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # crumpled paper jammed out of the top
    _crumple(d, [(14 + b, 14), (18 + b, 2), (24 + b, 8), (29 + b, 0), (34 + b, 7), (40 + b, 3), (44 + b, 14)])
    d.line((22 + b, 10, 26 + b, 5), fill=PAPER_D); d.line((33 + b, 10, 37 + b, 6), fill=PAPER_D)
    # body
    d.rectangle((3 + b, 13, 57 + b, 50), fill=BODY)
    d.rectangle((3 + b, 13, 57 + b, 17), fill=BODY_D)
    d.rectangle((3 + b, 46, 57 + b, 50), fill=BODY_D)
    # control panel = angry eyes (display)
    d.rectangle((9 + b, 20, 51 + b, 31), fill=PANEL)
    for ex, sgn in ((14, 1), (36, -1)):
        d.rectangle((ex + b, 24, ex + 9 + b, 29), fill=(150, 230, 255))
        d.rectangle((ex + 3 + b, 25, ex + 6 + b, 29), fill=C('k'))
        # angry brow
        if sgn > 0: d.polygon([(ex + b, 21), (ex + 9 + b, 24), (ex + b, 24)], fill=PANEL)
        else: d.polygon([(ex + b, 24), (ex + 9 + b, 21), (ex + 9 + b, 24)], fill=PANEL)
    # paper slot = mouth
    if mouth_open:
        d.rectangle((12 + b, 35, 48 + b, 44), fill=(40, 30, 40))
        for x in range(12, 48, 4): d.polygon([(x + b, 35), (x + 3 + b, 35), (x + 1 + b, 37)], fill=C('w'))
    else:
        d.rectangle((12 + b, 37, 48 + b, 40), fill=(40, 30, 40))
    # crumpled paper tongue hanging out
    _crumple(d, [(20 + b, 39), (34 + b, 39), (36 + b, 47), (31 + b, 51), (27 + b, 49), (22 + b, 53), (18 + b, 46)])
    d.line((24 + b, 43, 30 + b, 46), fill=PAPER_D)
    # little feet
    d.rectangle((7 + b, 50, 13 + b, 54), fill=C('M')); d.rectangle((47 + b, 50, 53 + b, 54), fill=C('M'))
    # side arm with stuck paper
    d.line((57 + b, 32, 61, 26), fill=C('k'), width=2)
    im = outline_img(im)
    d = ImageDraw.Draw(im)
    # blinking red error lamp
    on = (ring % 2 == 0)
    d.rectangle((50 + b, 15, 54 + b, 18), fill=LAMP if on else (120, 40, 40))
    if on: d.point((49 + b, 14), fill=(255, 200, 180)); d.point((55 + b, 14), fill=(255, 200, 180))
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _copyroom(a):
    a[:] = (54, 60, 80)
    for y in range(40, 166):
        tt = (y - 40) / 126; a[y] = (int(226 - 16 * tt), int(220 - 16 * tt), int(204 - 12 * tt))
    # bulletin board
    a[50:82, 8:50] = (150, 110, 74); a[52:80, 10:48] = (196, 160, 112)
    a[166:200] = (120, 112, 104)
    for x in range(0, WW, 12): a[166:200, x] = (104, 96, 90)
    return a


def _mini_printer(d, x, y, err=False):
    d.rectangle((x, y, x + 40, y + 26), fill=BODY, outline=C('k'))
    d.rectangle((x + 4, y + 4, x + 26, y + 10), fill=PANEL)
    d.rectangle((x + 30, y + 5, x + 34, y + 8), fill=LAMP if err else (120, 200, 120))
    d.rectangle((x + 6, y + 15, x + 34, y + 17), fill=(40, 30, 40))
    d.rectangle((x + 2, y + 26, x + 38, y + 44), fill=BODY_D, outline=C('k'))
    d.line((x + 4, y + 35, x + 36, y + 35), fill=C('M'))


# ---------- 最初の場面：会議の5分前、資料を印刷したら紙詰まり ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _copyroom(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # memo pins on the board
    for k, (px, py) in enumerate(((14, 56), (30, 60), (20, 68))):
        d.rectangle((px, py, px + 10, py + 8), fill=[(255, 240, 150), (190, 230, 255), (255, 200, 210)][k])
        d.point((px + 5, py + 1), fill=C('r'))
    # wall clock (5 min before)
    d.ellipse((98, 50, 122, 74), fill=(250, 250, 250), outline=C('k'))
    d.line((110, 62, 110, 53), fill=C('k')); d.line((110, 62, 104, 59), fill=C('r'))
    # printer on the right
    err = t > 1.4 and int(t * 6) % 2 == 0
    shake = (int(t * 30) % 3 - 1) if 1.4 < t < 1.8 else 0
    _mini_printer(d, 78 + shake, 120, err)
    if t > 1.4:
        # paper crumpling out
        _crumple(d, [(88 + shake, 122), (92 + shake, 112), (97 + shake, 118), (102 + shake, 110), (106 + shake, 121)])
        # error on the panel
        d.text((93 + shake, 127), 'E', font=font(9), fill=LAMP, anchor='mm')
    else:
        # a sheet coming out normally
        d.rectangle((86, 134 - int(t * 4), 112, 136), fill=PAPER, outline=C('k'))
    # paper reams on the floor
    for k in range(3): d.rectangle((10, 178 - k * 5, 30, 182 - k * 5), fill=PAPER, outline=C('M'))
    im.alpha_composite(HERO, (44, 150))
    return im


# ---------- バトル背景：コピーコーナー ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(222 - 18 * tt), int(216 - 18 * tt), int(200 - 14 * tt))
    # shelf with paper reams (right)
    a[56:104, 108:130] = (150, 110, 74)
    for yy in (70, 86, 102): a[yy:yy + 2, 108:130] = (110, 78, 50)
    a[118:131] = (120, 112, 104); a[118] = (146, 138, 128)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    for yy in (62, 78, 94):
        for k in range(2):
            d.rectangle((110 + k * 10, yy, 118 + k * 10, yy + 7), fill=PAPER, outline=C('M'))
            d.line((110 + k * 10, yy + 3, 118 + k * 10, yy + 3), fill=(120, 170, 230))
    # notice "紙詰まり注意" style sign (no text, just an exclamation)
    d.rectangle((6, 54, 26, 72), fill=(255, 230, 110), outline=C('k'))
    d.rectangle((15, 57, 17, 66), fill=C('k')); d.rectangle((15, 68, 17, 70), fill=C('k'))
    # scattered sheets on the floor
    for (x, y) in ((8, 120), (24, 124), (100, 122)):
        d.polygon([(x, y), (x + 10, y - 2), (x + 12, y + 4), (x + 2, y + 6)], fill=PAPER, outline=C('M'))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：のどあめ ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.polygon([(x - 2, y + 1), (x + 3, y + 4), (x - 2, y + 8)], fill=(120, 210, 150), outline=C('k'))
    d.polygon([(x + 17, y + 1), (x + 12, y + 4), (x + 17, y + 8)], fill=(120, 210, 150), outline=C('k'))
    d.ellipse((x + 2, y, x + 13, y + 9), fill=(170, 236, 190), outline=C('k'))
    d.point((x + 5, y + 2), fill=(250, 255, 250)); d.point((x + 6, y + 2), fill=(250, 255, 250))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-5, -4), (20, -4), (-5, 12), (20, 12)]: d.point((x + dx, y + dy), fill=(200, 255, 230))
