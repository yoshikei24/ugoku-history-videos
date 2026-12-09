"""第3話 見本：上司の「ちょっといい？」が あらわれた！（公開済み）
新しい話はこのファイルをコピーして、文字と絵の関数を書きかえる。"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixlib import C, font, outline_img, sprite, HERO, WW, WH

EP = 3
ENEMY = '上司の「ちょっといい？」'
SUBTITLE = '第3話　上司の「ちょっといい？」'   # タイトル画面の小さい字（17字まで）
INTRO_LABEL = '定時の 2分前…'                  # 最初の場面の時刻ラベル
INTRO_POP = 'ちょっといい？'                    # 最初の場面で点滅する文字
INTRO_POP_T = (1.9, 2.6); INTRO_POP_XY = (196, 196); INTRO_SHAKE = (2.0, 2.3)
LV = 5                  # 始まりのレベル（勝つと+1）
DMG, HEAL = 40, 20      # 受けるダメージ、どうぐで回復する量
CMD2 = 'きこえないフリ'  # 2番目のコマンド（その回だけの逃げ技）
ITEM = 'スマホ'          # どうぐの中身
MSG = [                 # 14行・1行15字まで・\nで2行まで（順番は固定）
    '上司の「ちょっといい？」が\nあらわれた！',          # 1 登場
    'きみは きこえないフリを した！',                    # 2 逃げ技を使う
    '…カタカタカタ。',                                  # 3 少し間
    'しかし 上司は\nとなりに すわった！',                # 4 失敗
    '「ちょっといい？」の こうげき！\n5分だけ だから！',  # 5 敵の攻撃
    'きみは 40の ダメージを うけた！',                   # 6 ダメージ（DMGと同じ数）
    'きみは スマホを 見た！',                           # 7 どうぐ
    '18:00に なった！\n定時のチカラで HPが 20 かいふく！', # 8 回復（HEALと同じ数）
    'きみは かえろうとした！',                          # 9 にげる
    'しかし 「あ、もう1コだけ」！',                      # 10 一番の笑いどころ
    'きみは「明日 朝イチで\nやります！」と 言った！',      # 11 たたかう
    'かいしんの いちげき！！',                          # 12
    '上司の「ちょっといい？」を\nたおした！',              # 13 勝利
    'けいけんち 3 を かくとく！\n交渉スキルが あがった！',  # 14 スキル
]
TELOP_APPEAR = '「ちょっといい？」'     # 登場の大きい字
TELOP_ATTACK = '5分だけ だから！'       # 攻撃の大きい字
TELOP_ESCAPE = 'もう1コだけ！！'        # にげる失敗の赤い箱（一番大事、10字まで）
NEXT_ENEMY = '金曜17時の会議'
SHARE = '定時に帰りたい人に 送ってね！'
DEFEAT = 'pop'          # 'dissolve'（消える）/ 'slide'（走り去る）/ 'pop'（はじける）
ATTACK_FX = 'shake'     # 'shake' / 'squeeze'（左右から押しつぶし）
SFX_INTRO = 'office'    # 'alarm' / 'train' / 'office' / 'chime' / 'phone'
SFX_ATTACK = 'voice'    # 'ring' / 'squeeze' / 'voice'
MON_POS = (39, 80)      # 敵の左上（敵の絵は幅60・高さ50くらいまで）
NEAR = (8.6, 9.8, 20)   # 失敗の場面で敵が近づく（なければ None）

CAPTION = '【出勤クエスト 第3話】上司の「ちょっといい？」が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩'
HASHTAGS = '#出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #定時退社'


# ---------- 敵の絵（ring=-1/0/1 揺れ, mouth_open=口を開く, flash=白く光る） ----------
def monster(ring=0, mouth_open=False, flash=False):
    W_, H_ = 56, 52
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = ring
    # tail
    d.polygon([(14, 34), (24, 38), (6, 46)], fill=C('w'))
    # bubble body
    d.ellipse((3 + b, 3, 52 + b, 40), fill=C('w'))
    d.ellipse((8 + b, 6, 22 + b, 14), fill=(255, 255, 255))
    # tie
    d.polygon([(26, 38), (31, 38), (29, 41)], fill=C('U'))
    d.polygon([(27, 41), (30, 41), (32, 49), (28.5, 51), (25, 49)], fill=C('u'))
    # eyes (raised brows, smiling eyes)
    d.arc((13 + b, 15, 22 + b, 23), 200, 340, fill=C('k'), width=2)
    d.arc((33 + b, 15, 42 + b, 23), 200, 340, fill=C('k'), width=2)
    d.line((12 + b, 12, 21 + b, 10), fill=C('k')); d.line((34 + b, 10, 43 + b, 12), fill=C('k'))
    # mouth
    mh = 8 if mouth_open else 5
    d.chord((18 + b, 23, 38 + b, 23 + mh * 2), 0, 180, fill=C('k'))
    d.rectangle((20 + b, 24, 36 + b, 25), fill=C('w'))
    # sweat-free blush
    d.point((12 + b, 26), fill=(250, 150, 140)); d.point((43 + b, 26), fill=(250, 150, 140))
    # documents in hand
    d.rectangle((44, 32, 53, 44), fill=(250, 250, 250)); d.rectangle((46, 30, 55, 42), fill=(240, 240, 240))
    for y in range(33, 41, 2): d.line((48, y, 53, y), fill=C('M'))
    # question mark
    d.fontmode = '1'; d.text((50, 0), '?', font=font(10), fill=(226, 72, 62))
    im = outline_img(im)
    if flash:
        a = np.array(im); m = a[..., 3] > 0; a[m, :3] = 255; im = Image.fromarray(a)
    return im

# ---------- 最初の場面（0〜3秒） ----------
def office_room(a):
    a[:] = (60, 64, 84)
    for y in range(40, 170): a[y] = (206, 210, 216)
    # window evening
    a[52:96, 78:128] = (90, 92, 106)
    for y in range(54, 94): tt = (y - 54) / 40; a[y, 80:126] = (int(250 - 60 * tt), int(170 - 60 * tt), int(110 + 30 * tt))
    for x in range(82, 126, 9): a[80 - (x % 5) * 3:94, x:x + 6] = (70, 60, 90)
    a[54:94, 102:104] = (90, 92, 106)
    a[170:200] = (130, 134, 150)
    return a
def clock(d, x, y, hh_mm):
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(250, 250, 250), outline=(34, 24, 32))
    d.line((x, y, x + 1, y - 6), fill=C('k')); d.line((x, y, x + 5, y + 2), fill=C('k'))
    d.fontmode = '1'; d.text((x, y + 15), hh_mm, font=font(10), fill=(226, 72, 62), anchor='mm')
def intro_scene(t):
    a = np.zeros((WH, WW, 3), np.uint8); office_room(a)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    clock(d, 30, 64, '17:58')
    # desk & pc
    d.rectangle((10, 150, 120, 156), fill=(170, 120, 80), outline=(34, 24, 32)); d.rectangle((14, 156, 18, 190), fill=(120, 84, 54)); d.rectangle((112, 156, 116, 190), fill=(120, 84, 54))
    d.rectangle((56, 122, 92, 146), fill=(40, 40, 50), outline=(34, 24, 32)); d.rectangle((59, 125, 89, 143), fill=(120, 190, 240) if int(t * 6) % 2 else (130, 200, 245))
    d.rectangle((72, 146, 76, 150), fill=(40, 40, 50))
    im.alpha_composite(HERO, (34, 136))
    # boss silhouette approaching
    if t > 1.2:
        bx = int(max(96, 140 - (t - 1.2) * 90))
        d.rectangle((bx, 118, bx + 16, 168), fill=(70, 74, 100)); d.ellipse((bx + 2, 104, bx + 14, 118), fill=(40, 30, 30))
        d.rectangle((bx + 7, 120, bx + 9, 134), fill=C('r'))
    return im


# ---------- バトル背景（枠は y=46〜131） ----------
def battle_bg():
    a = np.zeros((WH, WW, 3), np.uint8); a[:] = (16, 16, 34)
    y0, y1 = 46, 131
    a[y0:y1] = (206, 210, 216)
    a[52:84, 92:128] = (90, 92, 106)
    for y in range(54, 82): tt = (y - 54) / 28; a[y, 94:126] = (int(250 - 60 * tt), int(170 - 60 * tt), int(110 + 30 * tt))
    a[54:82, 109:111] = (90, 92, 106)
    a[118:131] = (130, 134, 150); a[118] = (150, 154, 170)
    a[60:84, 6:40] = (250, 250, 250); a[60:62, 6:40] = (160, 164, 180)
    im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    for k in range(3): d.line((10, 66 + k * 5, 32 - k * 5, 66 + k * 5), fill=(90, 140, 220))
    clock(d, 66, 58, '')
    d.rectangle((0, y0 - 1, WW - 1, y1), outline=(248, 244, 232))
    return im


# ---------- どうぐのアイコン ----------
def item_icon(img, x, y, t):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y - 4, x + 12, y + 16), 2, fill=(40, 40, 50), outline=C('k'))
    d.rectangle((x + 2, y - 2, x + 10, y + 13), fill=(120, 190, 240))
    d.fontmode = '1'; d.text((x + 6, y + 5), '18', font=font(8), fill=(255, 255, 255), anchor='mm')
    if int(t * 6) % 2 == 0:
        for k, (dx, dy) in enumerate([(-5, -5), (16, -5), (-5, 14), (16, 14)]): d.point((x + dx, y + dy), fill=(255, 240, 150))
