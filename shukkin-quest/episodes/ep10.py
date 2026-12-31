"""第10話：ボス：年末の締め切りが あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 10
ENEMY = 'ボス：年末の締め切り'
SUBTITLE = '第10話　ボス：年末の締め切り'
INTRO_LABEL = '仕事納めの日'
INTRO_POP = 'ゴゴゴゴ…'
INTRO_POP_T = (1.8, 2.6); INTRO_POP_XY = (135, 250); INTRO_SHAKE = (1.8, 2.4)
LV = 12
DMG, HEAL = 80, 25
CMD2 = 'しんこきゅう'
ITEM = 'みかん'
MSG = [
    'ボス：年末の締め切りが\nあらわれた！',
    'きみは しんこきゅうを\nした！',
    '…すー、はー。',
    'しかし カレンダーの\n残りは 1日だった！',
    '締め切りの こうげき！\n「年内で お願いします」',
    'きみは 80の\nダメージを うけた！',
    'きみは みかんを たべた！',
    'ビタミン チャージ！\nHPが 25 かいふく！',
    'きみは「お先に…」と\n帰ろうとした！',
    'しかし 全員が\n「ちょっといい？」！',
    'きみは 今までの\nスキルを 全部 つかった！',
    'かいしんの いちげき！！',
    'ボス：年末の締め切りを\nたおした！',
    'けいけんち 10 かくとく！\n全部の スキルが あがった！',
]
TELOP_APPEAR = 'ボス：年末の締め切り'
TELOP_ATTACK = '「年内で お願いします」'
TELOP_ESCAPE = '全員「ちょっといい？」'
TELOP_CRIT = 'スキル 全部のせ！！'
NEXT_ENEMY = 'キーボードの音が大きい人'
SHARE = '年末進行の人に 送ってね'
DEFEAT = 'pop'
ATTACK_FX = 'squeeze'
SFX_INTRO = 'office'
SFX_ATTACK = 'voice'
MON_POS = (36, 62)
NEAR = None

CAPTION = '【出勤クエスト 第10話】ボス：年末の締め切りが あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #年末あるある'

FIRE = (240, 110, 40); FIRE_L = (255, 200, 80); FIRE_D = (180, 40, 40)
PAPER = (246, 244, 236); PAPER_D = (200, 196, 186)
BOSS_RED = (190, 36, 48)


# ---------- 敵の絵：王冠をかぶった日めくりカレンダーのボス ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 66, 64
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # flame aura (behind)
    for (x, y, h) in ((4, 30, 22), (10, 18, 28), (56, 18, 28), (62, 30, 22)):
        d.polygon([(x - 4 + b, 60), (x + b, 60 - h - 8), (x + 4 + b, 60)], fill=FIRE_D)
        d.polygon([(x - 2 + b, 60), (x + b, 60 - h), (x + 2 + b, 60)], fill=FIRE)
    # crown
    d.polygon([(20 + b, 12), (20 + b, 3), (26 + b, 8), (33 + b, 0), (40 + b, 8), (46 + b, 3), (46 + b, 12)], fill=C('y'))
    d.rectangle((20 + b, 10, 46 + b, 13), fill=C('Y'))
    d.point((33 + b, 5), fill=C('r')); d.point((25 + b, 9), fill=C('u')); d.point((41 + b, 9), fill=C('u'))
    # calendar body
    d.rectangle((13 + b, 14, 53 + b, 58), fill=PAPER)
    d.rectangle((13 + b, 14, 53 + b, 24), fill=BOSS_RED)
    for x in (20, 30, 36, 46):  # rings
        d.rectangle((x + b, 12, x + 1 + b, 16), fill=C('M'))
    # page curl / stacked pages
    d.line((14 + b, 59, 52 + b, 59), fill=PAPER_D); d.line((15 + b, 60, 51 + b, 60), fill=PAPER_D)
    # angry eyes
    d.polygon([(18 + b, 29), (28 + b, 32), (28 + b, 35), (18 + b, 35)], fill=C('k'))
    d.polygon([(48 + b, 29), (38 + b, 32), (38 + b, 35), (48 + b, 35)], fill=C('k'))
    d.point((21 + b, 33), fill=C('r')); d.point((45 + b, 33), fill=C('r'))
    # mouth
    mh = 9 if mouth_open else 4
    d.rectangle((22 + b, 40, 44 + b, 40 + mh), fill=C('k'))
    for x in range(22, 44, 4):
        d.polygon([(x + b, 40), (x + 3 + b, 40), (x + 1 + b, 43)], fill=C('w'))
    if mouth_open:
        d.rectangle((28 + b, 46, 38 + b, 48), fill=(240, 110, 120))
    # left arm with red pen
    d.line((13 + b, 40, 5, 32), fill=BOSS_RED, width=2)
    d.rectangle((2, 22, 5, 32), fill=C('r')); d.rectangle((2, 20, 5, 22), fill=C('k'))
    # right arm with paper stack
    d.line((53 + b, 40, 60, 34), fill=BOSS_RED, width=2)
    for k in range(4): d.rectangle((56 - k % 2, 30 - k * 3, 65 - k % 2, 32 - k * 3), fill=PAPER, outline=PAPER_D)
    im = outline_img(im)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((33 + b, 19), '12/31', font=font(8), fill=C('w'), anchor='mm')
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _stack(d, x, y, n, shake=0):
    for k in range(n):
        dx = (k * 7) % 3 - 1 + (shake if k % 2 else -shake)
        d.rectangle((x + dx, y - k * 3, x + 18 + dx, y - k * 3 + 2), fill=PAPER, outline=PAPER_D)


# ---------- 最初の場面：仕事納めの夕方、書類の山が… ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8)
    a[:] = (54, 50, 70)
    for y in range(40, 170): a[y] = (196, 196, 206)
    # window: winter dusk
    for y in range(52, 96):
        tt = (y - 52) / 44; a[y, 78:128] = (int(60 + 120 * tt), int(50 + 40 * tt), int(110 - 20 * tt))
    a[52:96, 102:104] = (90, 92, 106); a[73:75, 78:128] = (90, 92, 106)
    a[170:200] = (128, 130, 146)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # snowflakes
    for k in range(7):
        sx = 80 + (k * 13) % 46; sy = 54 + int((t * 12 + k * 9) % 40)
        d.point((sx, sy), fill=(250, 250, 255))
    # wall calendar with the last day circled
    d.rectangle((14, 50, 46, 82), fill=PAPER, outline=C('k')); d.rectangle((14, 50, 46, 56), fill=BOSS_RED)
    d.text((30, 70), '31', font=font(14), fill=C('k'), anchor='mm')
    d.ellipse((19, 61, 41, 79), outline=C('r'))
    # desk
    d.rectangle((6, 150, 128, 156), fill=(170, 120, 80), outline=(34, 24, 32))
    d.rectangle((10, 156, 14, 190), fill=(120, 84, 54)); d.rectangle((120, 156, 124, 190), fill=(120, 84, 54))
    # pc
    d.rectangle((62, 124, 96, 146), fill=(40, 40, 50), outline=(34, 24, 32)); d.rectangle((65, 127, 93, 143), fill=(130, 200, 245))
    d.rectangle((76, 146, 80, 150), fill=(40, 40, 50))
    # paper piles: grow and tremble after 1.8s
    grow = 0 if t < 1.8 else min(10, int((t - 1.8) * 25))
    sh = (int(t * 20) % 2) if t > 1.8 else 0
    _stack(d, 100, 147, 6 + grow, sh)
    _stack(d, 10, 147, 4 + grow // 2, sh)
    im.alpha_composite(HERO, (38, 136))
    if t > 1.8:
        d.text((45, 128), '!', font=font(9), fill=C('y'), anchor='mm')
        if int(t * 8) % 2 == 0:
            im.alpha_composite(Image.new('RGBA', (WW, WH), (200, 30, 30, 40)))
    return im


# ---------- バトル背景：書類の柱がならぶ年末のボス部屋 ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(70 + 40 * tt), int(24 + 10 * tt), int(46 - 10 * tt))
    a[120:131] = (60, 30, 40); a[120] = (110, 60, 70)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    # paper pillars on both sides
    for px in (3, 116):
        for k in range(22):
            dx = (k * 5) % 3 - 1
            d.rectangle((px + dx, 118 - k * 3, px + 15 + dx, 120 - k * 3), fill=PAPER, outline=PAPER_D)
    # wall clock almost at 12
    d.ellipse((21, 49, 35, 63), fill=(240, 236, 220), outline=C('k'))
    d.line((28, 56, 28, 51), fill=C('k')); d.line((28, 56, 27, 51), fill=C('r'))
    # crossed-out days
    for x in (94, 104):
        d.rectangle((x, 51, x + 7, 58), fill=PAPER, outline=C('k'))
        d.line((x + 1, 52, x + 6, 57), fill=C('r')); d.line((x + 6, 52, x + 1, 57), fill=C('r'))
    # embers
    for (x, y) in ((22, 96), (40, 110), (98, 104), (110, 88), (30, 80), (104, 70)):
        d.point((x, y), fill=FIRE_L)
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：みかん ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.ellipse((x, y, x + 13, y + 11), fill=(250, 150, 40), outline=C('k'))
    d.point((x + 4, y + 3), fill=(255, 210, 140)); d.point((x + 5, y + 3), fill=(255, 210, 140))
    d.rectangle((x + 6, y - 1, x + 7, y + 1), fill=C('G'))
    d.polygon([(x + 8, y), (x + 13, y - 3), (x + 11, y + 1)], fill=C('g'), outline=C('k'))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (18, -4), (-4, 12), (18, 12)]: d.point((x + dx, y + dy), fill=(255, 240, 150))
