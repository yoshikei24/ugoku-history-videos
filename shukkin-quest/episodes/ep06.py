"""第6話：昼ごはん後の眠気が あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 6
ENEMY = '昼ごはん後の眠気'
SUBTITLE = '第6話　昼ごはん後の眠気'
INTRO_LABEL = '午後1時 すぎ…'
INTRO_POP = 'ウト…ウト…'
INTRO_POP_T = (1.4, 2.6); INTRO_POP_XY = (200, 250); INTRO_SHAKE = (1.6, 1.9)
LV = 8
DMG, HEAL = 55, 25
CMD2 = 'コーヒー'
ITEM = 'ミントガム'
MSG = [
    '昼ごはん後の眠気が\nあらわれた！',
    'きみは コーヒーを のんだ！',
    '…ズズッ。',
    'しかし カフェインが\nまだ 効いてこない！',
    '眠気の こうげき！\n「ちょっとだけ…」',
    'きみは 55の\nダメージを うけた！',
    'きみは ミントガムを かんだ！',
    'スースーする！\nHPが 25 かいふく！',
    'きみは 眠気から にげだした！',
    'しかし まぶたが\n勝手に しまった！',
    'きみは 立ち上がって\n水を のんだ！',
    'かいしんの いちげき！！',
    '昼ごはん後の眠気を\nたおした！',
    'けいけんち 6 を かくとく！\nたえるスキルが あがった！',
]
TELOP_APPEAR = '昼ごはん後の眠気'
TELOP_ATTACK = '「ちょっとだけ…」'
TELOP_ESCAPE = 'まぶたが しまる！！'
NEXT_ENEMY = '未読メール999件'
SHARE = '午後に眠い人に 送ってね！'
DEFEAT = 'pop'
ATTACK_FX = 'shake'
SFX_INTRO = 'chime'
SFX_ATTACK = 'voice'
MON_POS = (38, 78)
NEAR = (8.6, 9.8, 16)

CAPTION = '【出勤クエスト 第6話】昼ごはん後の眠気が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #午後の眠気'

CLOUD = (196, 176, 236); CLOUD_D = (140, 118, 196); CLOUD_L = (232, 224, 250)
PILLOW = (250, 250, 246)


def _z(d, x, y, s=1, col=(248, 244, 232)):
    w = 3 * s + 1
    d.line((x, y, x + w, y), fill=col); d.line((x + w, y, x, y + w), fill=col); d.line((x, y + w, x + w, y + w), fill=col)


# ---------- 敵の絵：ナイトキャップをかぶった、ねむそうな雲 ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 62, 52
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # fluffy cloud body
    for (x0, y0, x1, y1) in [(4, 22, 26, 44), (14, 12, 40, 38), (32, 16, 56, 42), (10, 28, 52, 48)]:
        d.ellipse((x0 + b, y0, x1 + b, y1), fill=CLOUD)
    for (x0, y0, x1, y1) in [(16, 14, 28, 22), (34, 18, 44, 24)]:
        d.ellipse((x0 + b, y0, x1 + b, y1), fill=CLOUD_L)
    d.rectangle((12 + b, 44, 50 + b, 47), fill=CLOUD_D)
    # night cap (blue, striped) with pompom
    d.polygon([(16 + b, 16), (40 + b, 14), (52 + b, 2), (30 + b, 6)], fill=C('u'))
    d.line((24 + b, 11, 44 + b, 8), fill=C('w'))
    d.rectangle((14 + b, 14, 42 + b, 18), fill=C('w'))
    d.ellipse((51 + b, 0, 57 + b, 6), fill=C('y'))
    # sleepy half-closed eyes (heavy lids)
    for ex in (20, 36):
        d.rectangle((ex + b, 26, ex + 7 + b, 30), fill=C('w'))
        d.rectangle((ex + b, 26, ex + 7 + b, 28), fill=CLOUD_D)
        d.rectangle((ex + 2 + b, 29, ex + 5 + b, 30), fill=C('k'))
        d.line((ex - 1 + b, 28, ex + 8 + b, 28), fill=C('k'))
    # blush
    d.rectangle((15 + b, 32, 18 + b, 33), fill=(240, 150, 170)); d.rectangle((44 + b, 32, 47 + b, 33), fill=(240, 150, 170))
    # mouth: big yawn or sleepy smile
    if mouth_open:
        d.ellipse((25 + b, 32, 37 + b, 43), fill=(60, 24, 40)); d.ellipse((28 + b, 38, 34 + b, 43), fill=(226, 100, 120))
    else:
        d.line((27 + b, 36, 30 + b, 38), fill=C('k')); d.line((30 + b, 38, 34 + b, 36), fill=C('k'))
    # pillow it holds
    d.rectangle((44 + b, 36, 60 + b, 46), fill=PILLOW)
    d.line((45 + b, 41, 59 + b, 41), fill=(210, 210, 220))
    im = outline_img(im)
    d = ImageDraw.Draw(im)
    # nose bubble (not outlined so it looks see-through)
    r = 3 if ring >= 0 else 5
    d.ellipse((34 + b, 30, 34 + b + r * 2, 30 + r * 2), outline=(170, 226, 246))
    d.point((35 + b + r // 2, 31 + r // 2), fill=C('w'))
    # Zzz
    _z(d, 2, 4, 1, (90, 70, 150)); _z(d, 8, 0, 1, (90, 70, 150))
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _office(a):
    a[:] = (60, 56, 80)
    for y in range(40, 168): a[y] = (232, 222, 196)
    # bright afternoon window
    a[50:108, 70:128] = (150, 150, 160)
    a[52:106, 72:126] = (150, 206, 246)
    a[52:106, 98:100] = (150, 150, 160); a[78:80, 72:126] = (150, 150, 160)
    # carpet
    a[168:200] = (110, 120, 150)
    for x in range(0, WW, 12): a[168:200, x] = (96, 104, 134)
    return a


# ---------- 最初の場面：お昼のあと、席に戻ると… ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _office(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # sun & warm light rays across the room
    d.ellipse((104, 56, 120, 72), fill=(255, 236, 150))
    for k in range(3):
        d.polygon([(76 + k * 14, 106), (84 + k * 14, 106), (60 + k * 14, 166), (48 + k * 14, 166)], fill=(250, 238, 196))
    # wall clock: 1:05
    d.ellipse((14, 50, 40, 76), fill=(250, 250, 250), outline=C('k'))
    d.line((27, 63, 27, 54), fill=C('k')); d.line((27, 63, 33, 66), fill=C('r'))
    # desk with monitor and empty lunch box
    d.rectangle((40, 150, 126, 156), fill=(170, 130, 90), outline=(34, 24, 32))
    d.rectangle((44, 156, 48, 172), fill=(120, 90, 60)); d.rectangle((118, 156, 122, 172), fill=(120, 90, 60))
    d.rectangle((92, 126, 120, 146), fill=(60, 64, 80), outline=C('k')); d.rectangle((95, 129, 117, 143), fill=(120, 170, 220))
    d.rectangle((103, 146, 109, 150), fill=(60, 64, 80))
    d.rectangle((72, 144, 88, 150), fill=(200, 70, 60), outline=C('k')); d.rectangle((74, 146, 86, 148), fill=(240, 240, 230))
    # hero nodding off
    nod = 2 if (t > 1.4 and int(t * 4) % 2 == 0) else 0
    im.alpha_composite(HERO, (52, 136 + nod))
    d = ImageDraw.Draw(im)
    if t > 1.4:
        for k in range(3):
            v = ((t - 1.4) * 0.8 + k * 0.33) % 1.0
            _z(d, 66 + k * 5 + int(math.sin(v * 6) * 2), 132 - int(v * 30), 1 + (k == 2), col=(90, 80, 150))
    return im


# ---------- バトル背景：ぽかぽかの午後のオフィス ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(250 - 20 * tt), int(226 - 26 * tt), int(170 - 20 * tt))
    # windows with sunny sky
    for wx in (4, 96):
        a[54:84, wx:wx + 34] = (170, 160, 150)
        a[56:82, wx + 2:wx + 32] = (150, 206, 246)
        a[56:82, wx + 16:wx + 18] = (170, 160, 150)
    # desks row in the back
    a[104:110, 0:WW] = (176, 136, 96)
    for mx in (8, 100):
        a[92:104, mx:mx + 16] = (70, 74, 92); a[94:102, mx + 2:mx + 14] = (120, 170, 220)
    # floor
    a[118:131] = (130, 136, 166); a[118] = (150, 156, 186)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    # sun
    d.ellipse((118, 58, 128, 68), fill=(255, 240, 160))
    # clock 1:05 high on wall
    d.ellipse((60, 50, 74, 64), fill=(250, 250, 250), outline=C('k'))
    d.line((67, 57, 67, 52), fill=C('k')); d.line((67, 57, 70, 59), fill=C('r'))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：ミントガム ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y + 2, x + 15, y + 11), fill=(90, 200, 160), outline=C('k'))
    d.rectangle((x + 2, y + 5, x + 13, y + 8), fill=(240, 250, 246))
    d.line((x + 4, y + 6, x + 11, y + 6), fill=(60, 150, 120))
    d.polygon([(x + 12, y + 2), (x + 15, y + 2), (x + 15, y - 1)], fill=(90, 200, 160))
    d.rectangle((x + 15, y - 2, x + 19, y + 4), fill=(248, 244, 232), outline=C('k'))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (20, -6), (-4, 14), (20, 14)]: d.point((x + dx, y + dy), fill=(200, 255, 240))
