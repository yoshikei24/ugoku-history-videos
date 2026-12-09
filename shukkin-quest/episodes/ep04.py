"""第4話：金曜17時の会議が あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 4
ENEMY = '金曜17時の会議'
SUBTITLE = '第4話　金曜17時の会議'
INTRO_LABEL = '金曜日 PM 4:59'
INTRO_POP = 'ピロン♪'
INTRO_POP_T = (1.4, 2.6); INTRO_POP_XY = (228, 176); INTRO_SHAKE = (1.4, 1.7)
LV = 6
DMG, HEAL = 50, 15
CMD2 = 'うなずく'
ITEM = 'チョコ'
MSG = [
    '金曜17時の会議が\nあらわれた！',
    'きみは だまって うなずいた！',
    '…うんうん。',
    'しかし「では ご意見を\nどうぞ」と ふられた！',
    '会議の こうげき！\n「では 次の議題へ」',
    'きみは 50の ダメージを うけた！',
    'きみは チョコを こっそり たべた！',
    '糖分チャージ！\nHPが 15 かいふく！',
    'きみは「お先に…」と 言った！',
    'しかし「議事録 よろしくね」！',
    'きみは「結論だけ\nいいですか？」と 言った！',
    'かいしんの いちげき！！',
    '金曜17時の会議を\nたおした！',
    'けいけんち 4 を かくとく！\nまとめスキルが あがった！',
]
TELOP_APPEAR = '金曜17時の会議'
TELOP_ATTACK = '「では 次の議題へ」'
TELOP_ESCAPE = '議事録よろしく！！'
NEXT_ENEMY = '給料日前の財布'
SHARE = '会議が長い人に 送ってね！'
DEFEAT = 'dissolve'
ATTACK_FX = 'shake'
SFX_INTRO = 'chime'
SFX_ATTACK = 'voice'
MON_POS = (38, 79)
NEAR = None

CAPTION = '【出勤クエスト 第4話】金曜17時の会議が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #会議あるある'


# ---------- 敵の絵：ホワイトボードの会議モンスター ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 60, 52
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # legs (stand)
    d.line((14, 38, 8, 51), fill=C('M'), width=2); d.line((46, 38, 52, 51), fill=C('M'), width=2)
    d.line((30, 38, 30, 50), fill=C('M'), width=2)
    # board
    d.rectangle((3 + b, 9, 57 + b, 40), fill=C('M'))
    d.rectangle((5 + b, 11, 55 + b, 38), fill=(250, 250, 250))
    # clock on top showing 17:00
    d.ellipse((24, 0, 36, 12), fill=C('w'), outline=C('k'))
    d.line((30, 6, 30, 2), fill=C('k')); d.line((30, 6, 27, 8), fill=C('r'))
    # agenda lines
    for k, y in enumerate((14, 18)):
        d.rectangle((8 + b, y, 11 + b, y + 2), fill=C('u'))
        d.line((13 + b, y + 1, 22 + b - k * 3, y + 1), fill=C('u'))
    d.rectangle((40 + b, 14, 53 + b, 20), fill=(255, 230, 120))
    # face
    d.polygon([(17 + b, 23), (25 + b, 26), (25 + b, 29), (17 + b, 29)], fill=C('k'))
    d.polygon([(43 + b, 23), (35 + b, 26), (35 + b, 29), (43 + b, 29)], fill=C('k'))
    d.point((19 + b, 27), fill=C('w')); d.point((41 + b, 27), fill=C('w'))
    mh = 6 if mouth_open else 3
    d.rectangle((22 + b, 31, 38 + b, 31 + mh), fill=C('k'))
    for x in range(22, 38, 4): d.polygon([(x + b, 31), (x + 3 + b, 31), (x + 1 + b, 33)], fill=C('w'))
    # marker arm
    d.line((57 + b, 28, 59, 22), fill=C('M'), width=2); d.rectangle((57, 17, 59, 22), fill=C('r'))
    # papers flying
    d.rectangle((0, 20, 4, 25), fill=(245, 245, 245)); d.rectangle((1, 30, 5, 35), fill=(245, 245, 245))
    im = outline_img(im)
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _office(a):
    a[:] = (60, 64, 84)
    for y in range(40, 170): a[y] = (206, 210, 216)
    a[52:96, 78:128] = (90, 92, 106)
    for y in range(54, 94):
        tt = (y - 54) / 40; a[y, 80:126] = (int(250 - 50 * tt), int(180 - 60 * tt), int(110 + 20 * tt))
    for x in range(82, 126, 9): a[80 - (x % 5) * 3:94, x:x + 6] = (70, 60, 90)
    a[54:94, 102:104] = (90, 92, 106)
    a[170:200] = (130, 134, 150)
    return a


# ---------- 最初の場面：金曜16:59、帰る準備をしていたら通知 ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _office(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    # calendar 金
    d.rectangle((14, 52, 44, 80), fill=(250, 250, 250), outline=C('k')); d.rectangle((14, 52, 44, 58), fill=C('r'))
    d.fontmode = '1'; d.text((29, 70), '金', font=font(14), fill=C('r'), anchor='mm')
    # desk, pc, bag
    d.rectangle((10, 150, 120, 156), fill=(170, 120, 80), outline=(34, 24, 32))
    d.rectangle((14, 156, 18, 190), fill=(120, 84, 54)); d.rectangle((112, 156, 116, 190), fill=(120, 84, 54))
    d.rectangle((60, 122, 96, 146), fill=(40, 40, 50), outline=(34, 24, 32)); d.rectangle((63, 125, 93, 143), fill=(130, 200, 245))
    d.rectangle((76, 146, 80, 150), fill=(40, 40, 50))
    d.rectangle((14, 138, 30, 150), fill=C('B'), outline=C('k')); d.arc((18, 133, 26, 141), 180, 360, fill=C('k'))
    im.alpha_composite(HERO, (36, 136))
    # notification on screen
    if t > 1.4:
        s = min(1.0, (t - 1.4) / 0.2)
        x0, y0 = 97, int(97 - 6 * (1 - s))
        d.rectangle((x0, y0, x0 + 34, y0 + 24), fill=(250, 250, 250), outline=C('k'))
        d.rectangle((x0, y0, x0 + 34, y0 + 4), fill=C('u'))
        d.text((x0 + 17, y0 + 10), '17:00', font=font(9), fill=C('r'), anchor='mm')
        d.text((x0 + 17, y0 + 18), '会議', font=font(9), fill=C('k'), anchor='mm')
    return im


# ---------- バトル背景：会議室 ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    a[y0:y1] = (214, 208, 196)
    a[52:84, 96:128] = (90, 92, 106)
    for y in range(54, 82):
        tt = (y - 54) / 28; a[y, 98:126] = (int(250 - 50 * tt), int(180 - 60 * tt), int(110 + 20 * tt))
    a[54:82, 111:113] = (90, 92, 106)
    # projector screen
    a[52:80, 6:40] = (250, 250, 250); a[50:52, 4:42] = (110, 112, 126)
    a[118:131] = (150, 110, 80); a[118] = (180, 140, 100)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    for k, h in enumerate((8, 14, 6, 18)):
        d.rectangle((11 + k * 7, 76 - h, 15 + k * 7, 76), fill=C('u'))
    d.line((9, 76, 37, 76), fill=C('M'))
    # chairs
    for x in (8, 104):
        d.rectangle((x, 104, x + 20, 118), fill=(70, 74, 100))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：チョコ ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + 14, y + 9), fill=(120, 70, 40), outline=C('k'))
    for i in range(1, 3): d.line((x + i * 5, y, x + i * 5, y + 9), fill=(90, 50, 30))
    d.rectangle((x + 8, y - 1, x + 15, y + 10), fill=(220, 60, 60), outline=C('k'))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (18, -4), (-4, 12), (18, 12)]: d.point((x + dx, y + dy), fill=(255, 240, 150))
