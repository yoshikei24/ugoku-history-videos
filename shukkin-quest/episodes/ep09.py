"""第9話：飲み会の二次会が あらわれた！"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 9
ENEMY = '飲み会の二次会'
SUBTITLE = '第9話　飲み会の二次会'
INTRO_LABEL = '一次会のあと…'
INTRO_POP = 'じゃ 二次会！'
INTRO_POP_T = (1.4, 2.6); INTRO_POP_XY = (200, 240); INTRO_SHAKE = (1.4, 1.7)
LV = 11
DMG, HEAL = 70, 20
CMD2 = 'にがわらい'
ITEM = 'ウーロン茶'
MSG = [
    '飲み会の二次会が\nあらわれた！',
    'きみは にがわらいで\nごまかした！',
    '…あはは。',
    'しかし「じゃあ 決まり！」\nと 肩を くまれた！',
    '二次会の こうげき！\n「1曲 入れといたよ」',
    'きみは 70の\nダメージを うけた！',
    'きみは ウーロン茶を\nのんだ！',
    'スッキリ！\nHPが 20 かいふく！',
    'きみは「お先に…」と\n帰ろうとした！',
    'しかし「もう一軒だけ」！',
    'きみは 終電の時刻を\nみせた！',
    'かいしんの いちげき！！',
    '飲み会の二次会を\nたおした！',
    'けいけんち 9 を かくとく！\nけつだんスキルが あがった！',
]
TELOP_APPEAR = '飲み会の二次会'
TELOP_ATTACK = '「1曲 入れといたよ」'
TELOP_ESCAPE = 'もう一軒だけ！！'
NEXT_ENEMY = 'ボス：年末の締め切り'
SHARE = '終電ダッシュ派に 送ってね！'
DEFEAT = 'slide'
ATTACK_FX = 'shake'
SFX_INTRO = 'chime'
SFX_ATTACK = 'voice'
MON_POS = (38, 74)
NEAR = (8.6, 9.8, 12)

CAPTION = '【出勤クエスト 第9話】飲み会の二次会が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #飲み会あるある'

LANT = (226, 52, 44); LANT_L = (250, 110, 80); LANT_D = (160, 30, 34)
CAP = (40, 30, 36); GLOW = (255, 214, 120)
NIGHT = (22, 26, 58); NOREN = (44, 62, 120)


def _lantern_body(d, x0, y0, x1, y1):
    d.ellipse((x0, y0, x1, y1), fill=LANT)
    # ribs
    h = y1 - y0
    for k in range(1, 6):
        y = y0 + h * k // 6
        d.line((x0 + 2, y, x1 - 2, y), fill=LANT_D)
    # highlight
    d.ellipse((x0 + 5, y0 + 4, x0 + 11, y0 + h // 2), fill=LANT_L)


# ---------- 敵の絵：マイクを持った赤ちょうちんモンスター ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 64, 56
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # hanging string
    d.line((32 + b, 0, 32 + b, 5), fill=CAP)
    # caps
    d.rectangle((20 + b, 5, 44 + b, 9), fill=CAP)
    d.rectangle((20 + b, 47, 44 + b, 51), fill=CAP)
    # body
    _lantern_body(d, 10 + b, 7, 54 + b, 49)
    # face: happy half-closed eyes
    d.arc((18 + b, 19, 28 + b, 27), 200, 340, fill=C('k'), width=2)
    d.arc((36 + b, 19, 46 + b, 27), 200, 340, fill=C('k'), width=2)
    # flushed cheeks
    d.rectangle((15 + b, 27, 19 + b, 29), fill=(255, 150, 150))
    d.rectangle((45 + b, 27, 49 + b, 29), fill=(255, 150, 150))
    # mouth
    if mouth_open:
        d.ellipse((24 + b, 28, 40 + b, 42), fill=C('k'))
        d.rectangle((29 + b, 37, 35 + b, 41), fill=(240, 110, 120))
    else:
        d.chord((24 + b, 26, 40 + b, 38), 0, 180, fill=C('k'))
    # tassel
    d.line((32 + b, 51, 32 + b, 55), fill=C('y'))
    # left arm with mic
    d.line((11 + b, 32, 4, 24), fill=CAP, width=2)
    d.rectangle((1, 22, 5, 27), fill=C('M'))
    d.ellipse((0, 16, 6, 22), fill=C('m'))
    # right arm waving "one more!"
    d.line((53 + b, 30, 60, 22), fill=CAP, width=2)
    d.rectangle((58, 16, 61, 22), fill=C('s'))
    im = outline_img(im)
    d = ImageDraw.Draw(im)
    # music notes
    if ring % 2 == 0:
        d.point((8, 9), fill=C('y')); d.line((9, 5, 9, 9), fill=C('y')); d.point((10, 5), fill=C('y'))
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im


def _night_street(a, t):
    a[:] = NIGHT
    for y in range(0, 130):
        tt = y / 130; a[y] = (int(18 + 20 * tt), int(20 + 18 * tt), int(52 + 30 * tt))
    rng = np.random.default_rng(9)
    for _ in range(20):
        x, y = rng.integers(0, WW), rng.integers(28, 100)
        a[y, x] = (230, 230, 255)
    # far buildings with lit windows
    for bx, bw, bh in ((0, 26, 60), (24, 30, 80), (92, 22, 70), (112, 23, 90)):
        a[150 - bh:150, bx:bx + bw] = (34, 36, 66)
        for wy in range(150 - bh + 5, 146, 9):
            for wx in range(bx + 3, bx + bw - 4, 7):
                if (wx + wy) % 3: a[wy:wy + 4, wx:wx + 4] = (250, 220, 140)
    # sidewalk
    a[184:WH] = (70, 70, 88)
    for x in range(0, WW, 16): a[184:WH, x] = (56, 56, 72)
    return a


def _person(d, x, y, col, arm_up):
    d.rectangle((x + 2, y, x + 8, y + 6), fill=(244, 196, 156), outline=C('k'))
    d.rectangle((x + 1, y + 7, x + 9, y + 20), fill=col, outline=C('k'))
    d.rectangle((x + 2, y + 21, x + 4, y + 28), fill=(40, 40, 56)); d.rectangle((x + 6, y + 21, x + 8, y + 28), fill=(40, 40, 56))
    if arm_up: d.line((x + 9, y + 9, x + 13, y + 1), fill=C('k'), width=2)
    else: d.line((x + 9, y + 9, x + 12, y + 17), fill=C('k'), width=2)


# ---------- 最初の場面：一次会が終わって店の前。帰ろうとしたら… ----------
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); _night_street(a, t)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im); d.fontmode = '1'
    # moon
    d.ellipse((10, 104, 24, 118), fill=(250, 240, 190))
    # shop front (right)
    d.rectangle((66, 128, 134, 184), fill=(120, 84, 54), outline=C('k'))
    d.rectangle((66, 124, 134, 130), fill=(60, 40, 30))
    d.rectangle((72, 146, 128, 184), fill=(250, 220, 150))
    # noren curtains
    for k in range(4):
        d.rectangle((72 + k * 14, 132, 84 + k * 14, 150), fill=NOREN, outline=C('k'))
    # small lantern by the door
    sw = int(math.sin(t * 4) * 1)
    d.line((70, 130, 70 + sw, 136), fill=CAP)
    _lantern_body(d, 63 + sw, 136, 77 + sw, 154)
    # coworkers cheering in front of the shop
    up = t > 1.4 and int(t * 6) % 2 == 0
    _person(d, 92, 156, C('u'), up)
    _person(d, 110, 156, C('g'), not up if t > 1.4 else False)
    # hero walking away toward the station (left), looking back after the call
    hx = 30 - int(min(t, 1.4) * 6)
    im.alpha_composite(HERO, (hx, 160))
    if t > 1.4:
        d.text((hx + 7, 152), '!', font=font(9), fill=C('y'), anchor='mm')
    return im


# ---------- バトル背景：二次会のカラオケ部屋 ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    for y in range(y0, y1):
        tt = (y - y0) / (y1 - y0); a[y] = (int(70 - 20 * tt), int(40 - 10 * tt), int(96 - 20 * tt))
    a[116:131] = (50, 30, 60); a[116] = (90, 60, 110)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    # monitor with lyric bars (no words)
    d.rectangle((98, 56, 130, 80), fill=(30, 30, 40), outline=C('k'))
    d.rectangle((100, 58, 128, 78), fill=(60, 110, 200))
    d.rectangle((103, 66, 125, 68), fill=C('w')); d.rectangle((103, 71, 118, 73), fill=C('y'))
    # mirror ball
    d.line((20, y0, 20, 54), fill=C('m'))
    d.ellipse((14, 54, 26, 66), fill=C('m'), outline=C('M'))
    for (px, py) in ((17, 57), (22, 60), (18, 62)): d.point((px, py), fill=C('w'))
    # light dots on walls
    for (x, y, c) in ((8, 84, 'y'), (32, 74, 'c'), (90, 92, 'r'), (60, 52, 'y'), (124, 96, 'c')):
        d.rectangle((x, y, x + 1, y + 1), fill=C(c))
    # sofa
    d.rectangle((4, 100, 34, 116), fill=(150, 40, 70), outline=C('k'))
    d.rectangle((100, 100, 130, 116), fill=(150, 40, 70), outline=C('k'))
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐ：ウーロン茶 ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.polygon([(x + 1, y - 2), (x + 13, y - 2), (x + 12, y + 11), (x + 2, y + 11)], fill=(220, 236, 244), outline=C('k'))
    d.polygon([(x + 2, y + 2), (x + 12, y + 2), (x + 11, y + 10), (x + 3, y + 10)], fill=(176, 110, 46))
    d.rectangle((x + 4, y + 3, x + 7, y + 5), fill=(236, 246, 250))
    d.rectangle((x + 8, y + 5, x + 10, y + 7), fill=(236, 246, 250))
    d.line((x + 10, y - 6, x + 8, y + 4), fill=C('r'))
    if int(t * 6) % 2 == 0:
        for dx, dy in [(-4, -4), (18, -4), (-4, 12), (18, 12)]: d.point((x + dx, y + dy), fill=(200, 255, 230))
