"""出勤クエスト 動画エンジン

使い方:
  python3 engine.py episodes/ep04.py            # videos/ep04.mp4 を作る（31秒・1080x1920・音つき）
  python3 engine.py episodes/ep04.py --sheet    # 確認用のコマ一覧 sheet_ep04.png を作る

話ごとの中身（敵の絵・背景・セリフ・効果音の種類）は episodes/epNN.py に書く。
書き方は episodes/ep03.py（見本）と episodes/TEMPLATE.md を見る。
"""
import sys, os, math, subprocess, importlib.util, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw
from pixlib import HERO, box, text, pop_txt, sprite, outline_img, C, font, HEART, STAR, CURSOR, ease, clamp, BW_, BH_, SCALE, FPS

WW, WH = 135, 240
D = os.path.dirname(os.path.abspath(__file__))
FULL = 36.0          # 内部タイムライン（20〜25秒は使わない）
TOTAL = 31.0         # 完成動画の長さ
def remap(tt): return tt if tt < 20 else tt + 5

# メッセージの時間枠（14行固定）
SLOTS = [(3.3, 5.2), (6.4, 7.6), (7.6, 8.6), (8.6, 9.8), (9.8, 11.0), (11.0, 12.2), (13.6, 14.8), (14.8, 16.2),
         (17.0, 18.2), (18.2, 20.0), (25.6, 26.8), (26.8, 28.0), (28.0, 29.2), (29.2, 31.0)]
MENU = [(5.2, 6.1, 1, [5.6]), (12.2, 13.0, 2, [12.6]), (16.2, 17.0, 3, [16.6]), (25.0, 25.6, 0, [25.3])]
DISSOLVE = np.random.default_rng(5).random((80, 80))


def load_episode(path):
    spec = importlib.util.spec_from_file_location('ep', path)
    ep = importlib.util.module_from_spec(spec); spec.loader.exec_module(ep)
    dflt = dict(LIKE='わかる人は いいね！', TELOP_CRIT='かいしんの いちげき！！', DEFEAT='dissolve', ATTACK_FX='shake',
                SFX_INTRO='alarm', SFX_ATTACK='ring', SFX_DEFEAT=None, INTRO_SHAKE=(0.8, 2.6), INTRO_POP_T=(0.8, 2.6),
                INTRO_POP_XY=(212, 250), MON_POS=(40, 80), NEAR=None, SUBTITLE=None)
    for k, v in dflt.items():
        if not hasattr(ep, k): setattr(ep, k, v)
    if ep.SUBTITLE is None: ep.SUBTITLE = f'第{ep.EP}話　{ep.ENEMY}'
    if ep.SFX_DEFEAT is None: ep.SFX_DEFEAT = ep.DEFEAT
    assert len(ep.MSG) == 14, 'MSGは14行'
    ep.MON = {(r, m, f): ep.monster(r, m, f) for r in (-1, 0, 1) for m in (False, True) for f in (False, True)}
    ep.BG = ep.battle_bg()
    return ep


def hp_at(ep, t):
    a, b = 100 - ep.DMG, 100 - ep.DMG + ep.HEAL
    if t < 10.4: return 100
    if t < 11.2: return int(100 - ep.DMG * ease((t - 10.4) / 0.8))
    if t < 14.9: return a
    if t < 15.6: return int(a + ep.HEAL * ease((t - 14.9) / 0.7))
    return b


def status(ep, du, t):
    box(du, 8, 50, 262, 88)
    text(du, 18, 56, 'きみ（会社員）', 12)
    text(du, 150, 56, f'Lv {ep.LV}' if t < 30 else f'Lv {ep.LV + 1}', 12, col=(252, 214, 84) if t >= 30 else (248, 244, 232))
    hp = hp_at(ep, t)
    col = (120, 220, 100) if hp > 50 else ((252, 214, 84) if hp > 25 else (226, 72, 62))
    if 11.0 < t < 14.9 and int(t * 4) % 2 == 0: col = (226, 72, 62)
    text(du, 18, 72, 'HP', 12); du.rectangle((40, 74, 182, 82), fill=(20, 16, 30)); du.rectangle((41, 75, 41 + int(140 * hp / 100), 81), fill=col)
    text(du, 190, 72, f'{hp}/100', 12)


def dialog(ep, du, t):
    cur = None
    for (a, b), s in zip(SLOTS, ep.MSG):
        if a <= t < b: cur = (a, s)
    box(du, 8, 266, 262, 326)
    if not cur: return
    a, s = cur
    n = int((t - a) * 24); k = n
    for i, ln in enumerate(s.split('\n')):
        if k <= 0: break
        text(du, 18, 276 + i * 22, ln[:k], 14); k -= len(ln)
    if n > len(s) and int(t * 3) % 2 == 0: du.polygon([(246, 314), (254, 314), (250, 319)], fill=(248, 244, 232))


def menu(ep, du, t):
    cmds = ['たたかう', ep.CMD2, 'どうぐ', 'にげる']
    act = None
    for m in MENU:
        if m[0] <= t < m[1] + 0.4: act = m
    box(du, 8, 330, 262, 400)
    if not act: return
    ts, tc, tgt, moves = act
    idx = tgt if t >= moves[0] else 0
    for i, cm in enumerate(cmds):
        x = 34 + (i % 2) * 120; y = 344 + (i // 2) * 28
        sel = (i == idx)
        if sel and t >= tc and int(t * 12) % 2 == 0: continue
        text(du, x, y, cm, 14 if len(cm) <= 6 else 12, col=(252, 214, 84) if sel else (248, 244, 232))
        if (sel and int(t * 4) % 2 == 0) or (sel and t >= tc):
            du.polygon([(x - 14, y + 3), (x - 6, y + 8), (x - 14, y + 13)], fill=(248, 244, 232))
    if tgt == 2 and t >= tc - 0.3:
        box(du, 150, 300, 262, 330, fill=(28, 36, 82))
        text(du, 172, 308, ep.ITEM, 13, col=(252, 214, 84))
        du.polygon([(160, 311), (166, 315), (160, 319)], fill=(248, 244, 232))


def like_guide(ep, du, ui, u):
    if u < 0 or u > 3.0: return
    box(du, 70, 100, 226, 124, fill=(248, 244, 232), border=(226, 72, 62))
    text(du, 148, 112, ep.LIKE, 13, col=(226, 72, 62), anchor='mm', shadow=False)
    ax = 230 + int(abs(math.sin(u * 7)) * 3)
    du.polygon([(ax, 107), (ax + 6, 112), (ax, 117)], fill=(226, 72, 62))
    ui.alpha_composite(HEART.resize((HEART.width * 2, HEART.height * 2), Image.NEAREST), (242, 104))


def end_ui(ep, du, ui, u):
    ov = Image.new('RGBA', (BW_, BH_), (10, 10, 30, 170)); ui.alpha_composite(ov)
    box(du, 18, 60, 252, 130, fill=(110, 66, 38))
    text(du, 135, 80, f'第{ep.EP + 1}話へ つづく…', 20, anchor='mm', col=(252, 214, 84))
    text(du, 135, 110, f'つぎの敵：{ep.NEXT_ENEMY}', 12, anchor='mm')
    if u > 0.4:
        box(du, 18, 140, 252, 176, fill=(28, 36, 82))
        text(du, 135, 158, ep.SHARE, 14, anchor='mm', col=(252, 214, 84))
        x, y = 228, 150
        du.polygon([(x, y + 6), (x + 14, y), (x + 6, y + 14)], fill=(248, 244, 232)); du.line((x + 14, y, x + 5, y + 8), fill=(110, 120, 170))
    if u > 0.8:
        tapped = u > 2.3
        bw = 120 if not tapped or u - 2.3 > 0.15 else 128
        x0 = 135 - bw // 2
        du.rectangle((x0, 196, x0 + bw, 224), fill=(248, 244, 232) if tapped else (86, 140, 224))
        du.rectangle((x0, 196, x0 + bw, 224), outline=(34, 24, 32))
        text(du, 135, 210, 'フォロー中 ✓' if tapped else '＋ フォロー', 14, anchor='mm', col=(86, 140, 224) if tapped else (255, 255, 255), shadow=not tapped)
        if tapped and u - 2.3 < 0.6:
            v = u - 2.3
            for i in range(8):
                a = i / 8 * 2 * math.pi; rr = 20 + v * 120
                ui.alpha_composite(STAR, (int(133 + math.cos(a) * rr * 1.4), int(208 + math.sin(a) * rr * 0.7)))
    if 1.3 < u < 3.1:
        v = u - 1.3
        px = 230 - 80 * ease(v / 0.8); py = 290 - 80 * ease(v / 0.8) + (2 if 0.85 < v < 1.05 else 0)
        ui.alpha_composite(CURSOR.resize((CURSOR.width * 2, CURSOR.height * 2), Image.NEAREST), (int(px), int(py)))
    if u > 2.6: text(du, 135, 250, 'フォローで つづきが 見られるよ', 13, anchor='mm')


def big(du, s, y, col=(226, 72, 62), sz=24):
    sz = min(sz, int(230 / max(1, len(s)) * 1.05))
    pop_txt(du, 135, y, s, max(14, sz), col=col)


def frame(ep, t):
    ui = Image.new('RGBA', (BW_, BH_), (0, 0, 0, 0)); du = ImageDraw.Draw(ui)
    shake = 0; tint = None
    if t < 3.0:
        w = ep.intro_scene(t)
        box(du, 26, 30, 244, 92, fill=(110, 66, 38)); text(du, 135, 52, '出勤クエスト', 26, anchor='mm', col=(252, 214, 84))
        text(du, 135, 79, ep.SUBTITLE, 12 if len(ep.SUBTITLE) <= 17 else 11, anchor='mm')
        if t < 2.6:
            box(du, 40, 190, 190, 226, fill=(28, 36, 82))
            text(du, 115, 208, ep.INTRO_LABEL, 18 if len(ep.INTRO_LABEL) <= 8 else 14, anchor='mm', col=(252, 214, 84))
        a, b = ep.INTRO_POP_T
        if a < t < b and int(t * 8) % 2 == 0: pop_txt(du, ep.INTRO_POP_XY[0], ep.INTRO_POP_XY[1], ep.INTRO_POP, 18, col=(255, 255, 255))
        a, b = ep.INTRO_SHAKE
        if a < t < b: shake = 1
        out = w.resize((BW_, BH_), Image.NEAREST)
        if t > 2.5:
            v = (t - 2.5) / 0.5; dd = ImageDraw.Draw(out)
            for k in range(0, BH_, 16): dd.rectangle((0, k, BW_, k + int(16 * v)), fill=(0, 0, 0))
        out.alpha_composite(ui)
    else:
        w = ep.BG.copy()
        ring = 0; mouth = False; flash = False; mx, my = ep.MON_POS; show = True
        bob = int(t * 3) % 2
        if 3.3 <= t < 4.4: ring = [-1, 1][int(t * 16) % 2]; mouth = True
        if 9.8 <= t < 11.0:
            ring = [-1, 1][int(t * 20) % 2]; mouth = True
            if t < 10.3: my = ep.MON_POS[1] - int(math.sin((t - 9.8) / 0.5 * math.pi) * 8)
        if ep.NEAR and ep.NEAR[0] <= t < ep.NEAR[1]: mx = ep.MON_POS[0] + int(ease((t - ep.NEAR[0]) / 0.4) * ep.NEAR[2])
        if 26.8 <= t < 27.6: flash = int(t * 14) % 2 == 0; mx = ep.MON_POS[0] + (int(t * 30) % 3 - 1) * 2
        img_m = ep.MON[(ring, mouth, flash)]
        dw = ImageDraw.Draw(w)
        if t >= 27.8:
            v = clamp((t - 27.8) / 0.9)
            if ep.DEFEAT == 'slide':
                mx = ep.MON_POS[0] + int(v * v * 140); show = v < 1
            elif ep.DEFEAT == 'pop':
                show = t < 28.05
                if show: img_m = ep.MON[(0, True, True)]
            else:
                a = np.array(img_m); hh, ww_ = a.shape[:2]; yy = np.arange(hh)[:, None] / hh
                kill = DISSOLVE[:hh, :ww_] * 0.5 + (1 - yy) * 0.5 < v * 1.1
                a[kill, 3] = 0
                a[..., :3] = (a[..., :3] * (1 - v * 0.5) + np.array([120, 60, 160]) * v * 0.5).astype(np.uint8)
                img_m = Image.fromarray(a); show = v < 1
        if show:
            if t < 3.5:
                v = clamp((t - 3.0) / 0.5)
                a = np.array(img_m); a[DISSOLVE[:a.shape[0], :a.shape[1]] > v, 3] = 0; img_m = Image.fromarray(a)
            w.alpha_composite(img_m, (int(mx), int(my + (bob if t < 26.8 else 0))))
        if ep.DEFEAT == 'pop' and 28.05 <= t < 28.7:
            v = (t - 28.05) / 0.65
            cx = ep.MON_POS[0] + img_m.width // 2; cy = ep.MON_POS[1] + img_m.height // 2
            for k in range(10):
                aa = k / 10 * 2 * math.pi; rr = 6 + v * 40
                w.alpha_composite(STAR, (int(cx + math.cos(aa) * rr), int(cy + math.sin(aa) * rr * 0.8)))
            if v < 0.4: pop_txt(du, 135, 200, 'パチン！', 20, col=(255, 255, 255))
        if 7.6 <= t < 8.6:
            w.alpha_composite(Image.new('RGBA', (WW, WH), (0, 0, 20, 130)))
        if 13.6 <= t < 14.8: ep.item_icon(w, 62, 62, t)
        if 26.6 <= t < 26.9: w.alpha_composite(Image.new('RGBA', (WW, WH), (255, 255, 255, 200)))
        if 26.8 <= t < 27.4:
            v = min((t - 26.8) / 0.25, 1)
            dw.line((40, 70, 40 + 60 * v, 70 + 50 * v), fill=(255, 255, 255), width=2)
        out = w.resize((BW_, BH_), Image.NEAREST)
        if 10.3 <= t < 10.9:
            shake = 4; tint = (226, 40, 40, 90 if int(t * 12) % 2 == 0 else 0)
        if 26.8 <= t < 27.2: shake = 3
        if ep.ATTACK_FX == 'squeeze' and 10.2 <= t < 11.0:
            v = math.sin((t - 10.2) / 0.8 * math.pi); dd = ImageDraw.Draw(out)
            dd.rectangle((0, 92, int(50 * v), 262), fill=(20, 16, 30)); dd.rectangle((BW_ - int(50 * v), 92, BW_, 262), fill=(20, 16, 30))
        status(ep, du, t); dialog(ep, du, t); menu(ep, du, t)
        box(du, 30, 20, 240, 42, fill=(110, 66, 38)); text(du, 135, 31, f'出勤クエスト　第{ep.EP}話', 12, anchor='mm', col=(252, 214, 84))
        if 3.4 <= t < 5.0: big(du, ep.TELOP_APPEAR, 132, col=(255, 255, 255), sz=22)
        if 10.0 <= t < 11.0: big(du, ep.TELOP_ATTACK, 150, sz=26)
        if 10.4 <= t < 12.2: pop_txt(du, 135, 236, f'-{ep.DMG}', 28, col=(226, 72, 62))
        if 14.9 <= t < 16.2: pop_txt(du, 135, 236, f'+{ep.HEAL}', 24, col=(120, 220, 100))
        if 18.3 <= t < 20.0:
            sc = 1 + 0.15 * math.exp(-(t - 18.3) * 8)
            box(du, 22, 140, 248, 200, fill=(160, 40, 40))
            sz = min(26, int(210 / max(1, len(ep.TELOP_ESCAPE))))
            text(du, 135, 170, ep.TELOP_ESCAPE, int(sz * sc), anchor='mm', col=(255, 255, 255))
        if 26.8 <= t < 28.0: big(du, ep.TELOP_CRIT, 150, col=(252, 214, 84), sz=20)
        if 29.2 <= t < 31.0:
            r = np.random.default_rng(int(t * 6))
            for k in range(8): ui.alpha_composite(STAR, (int(r.uniform(20, 240)), int(r.uniform(100, 250))))
            big(du, 'LEVEL UP！', 160, col=(252, 214, 84), sz=26)
        like_guide(ep, du, ui, t - 12.3)
        if t >= 31.0: end_ui(ep, du, ui, t - 31.0)
        out.alpha_composite(ui)
        if tint: out.alpha_composite(Image.new('RGBA', (BW_, BH_), tint))
        if 3.0 <= t < 3.3:
            v = 1 - (t - 3.0) / 0.3; dd = ImageDraw.Draw(out)
            for k in range(0, BH_, 16): dd.rectangle((0, k, BW_, k + int(16 * v)), fill=(0, 0, 0))
    out = out.convert('RGB')
    if shake:
        r = np.random.default_rng(int(t * 30))
        out = Image.fromarray(np.roll(np.roll(np.array(out), int(r.integers(-shake, shake + 1)), 0), int(r.integers(-shake, shake + 1)), 1))
    return out.resize((BW_ * SCALE, BH_ * SCALE), Image.NEAREST)


# ---------------- sound ----------------
def make_sound(ep, path):
    SR = 44100; T = FULL; n = int(SR * T); t = np.arange(n) / SR
    out = np.zeros(n); rng = np.random.default_rng(1)
    def sq(ph, duty=0.5): return np.where(ph % 1 < duty, 1.0, -1.0)
    def tone(at, f, dur, amp=0.2, duty=0.5, slide=0):
        m = (t >= at) & (t < at + dur); x = t[m] - at; ph = np.cumsum(f + slide * x) / SR
        out[m] += amp * sq(ph, duty) * np.clip((dur - x) / 0.02, 0, 1)
    def noise(at, dur, amp=0.2, hold=8):
        m = (t >= at) & (t < at + dur); k = int(m.sum()); r = np.repeat(rng.uniform(-1, 1, k // hold + 1), hold)[:k]; x = t[m] - at
        out[m] += amp * r * np.exp(-x * 5 / dur)
    def arp(at, fs, st=0.07, amp=0.18, duty=0.25):
        for i, f in enumerate(fs): tone(at + i * st, f, st * 0.95, amp, duty)
    N = dict(F4=349.2, G4=392, A4=440, B4=493.9, C5=523.3, D5=587.3, E5=659.3, F5=698.5, G5=784, A5=880, B5=987.8, C6=1046.5, E6=1318.5, G6=1568)
    si = ep.SFX_INTRO
    if si == 'alarm':
        for k in range(30): tone(0.8 + k * 0.06, [1800, 2100][k % 2], 0.05, 0.12, 0.5)
    elif si == 'train':
        for k in range(10): noise(0.8 + k * 0.13, 0.1, 0.12 + k * 0.01, 30)
        tone(1.6, 1400, 0.4, 0.06, 0.5, slide=-800); noise(2.0, 0.5, 0.3, 1)
    elif si == 'office':
        for k in range(12): tone(0.3 + k * 0.07, 1500 + (k % 3) * 200, 0.03, 0.06, 0.25)
        for k in range(3): tone(1.2 + k * 0.3, 120, 0.08, 0.12, 0.5)
        tone(1.9, 700, 0.12, 0.15, 0.5, slide=1500); tone(2.05, 900, 0.15, 0.15, 0.5, slide=2500)
    elif si == 'chime':
        for k, f in enumerate([N['E5'], N['C5'], N['D5'], N['G5'] / 2 * 1.5]): tone(0.9 + k * 0.35, f, 0.33, 0.12, 0.5)
    elif si == 'coin':
        for k, f in enumerate([2600, 3100, 2200]): tone(1.0 + k * 0.18, f, 0.06, 0.1, 0.25); tone(1.03 + k * 0.18, f * 1.5, 0.08, 0.06, 0.25)
        tone(1.8, 500, 0.5, 0.08, 0.5, slide=-300)
    elif si == 'phone':
        for k in range(4): tone(0.8 + k * 0.4, 1300, 0.25, 0.1, 0.5); tone(0.8 + k * 0.4, 1600, 0.25, 0.06, 0.25)
    tone(2.5, 200, 0.5, 0.15, 0.5, slide=2000); noise(2.5, 0.5, 0.1, 3)
    arp(3.1, [N['A4'], N['C5'], N['E5'], N['A5']], 0.06, 0.16)
    def blip(a): tone(a, 1200, 0.03, 0.12, 0.25)
    def ok(a): tone(a, 880, 0.04, 0.14, 0.5); tone(a + 0.045, 1320, 0.06, 0.14, 0.5)
    for a in (5.6, 12.6, 16.6, 25.3): blip(a)
    for a in (6.1, 13.0, 13.6, 17.0, 25.6): ok(a)
    tone(7.6, 600, 0.8, 0.08, 0.5, slide=-500)
    sa = ep.SFX_ATTACK
    if sa == 'ring':
        for k in range(20): tone(9.9 + k * 0.05, [1900, 2300][k % 2], 0.04, 0.1, 0.5)
    elif sa == 'squeeze':
        for k in range(6): noise(9.9 + k * 0.16, 0.14, 0.25, 12); tone(9.9 + k * 0.16, 180, 0.1, 0.12, 0.5, slide=-300)
    else:  # voice
        for k in range(5): tone(9.9 + k * 0.2, 500 + (k % 2) * 150, 0.12, 0.14, 0.5, slide=800)
    noise(10.3, 0.45, 0.45, 20); tone(10.3, 150, 0.3, 0.2, 0.5, slide=-200)
    arp(14.9, [N['C5'], N['E5'], N['G5'], N['C6']], 0.06, 0.14, 0.5)
    arp(17.1, [N['C5'], N['D5'], N['E5'], N['F5'], N['G5']], 0.04, 0.1)
    tone(18.3, 140, 0.6, 0.22, 0.5); tone(18.3, 147, 0.6, 0.15, 0.5)
    noise(26.6, 0.1, 0.3, 2); tone(26.8, 2000, 0.25, 0.18, 0.25, slide=-6000); noise(26.85, 0.35, 0.4, 10)
    sd = ep.SFX_DEFEAT
    if sd == 'slide': noise(27.8, 0.9, 0.15, 25); tone(27.8, 700, 0.9, 0.08, 0.5, slide=600)
    elif sd == 'pop': noise(28.05, 0.15, 0.5, 2); tone(28.05, 1800, 0.4, 0.12, 0.25, slide=-3000)
    else: tone(27.8, 900, 0.9, 0.15, 0.5, slide=-900)
    tt = 29.2
    for nn, dd in [('C5', .12), ('E5', .12), ('G5', .12), ('C6', .36), ('G5', .12), ('C6', .6)]:
        tone(tt, N[nn], dd * 0.95, 0.2, 0.5); tone(tt, N[nn] / 2, dd * 0.95, 0.1, 0.25); tt += dd
    tone(33.6, N['B5'], 0.07, 0.15); tone(33.67, N['E6'], 0.3, 0.15)
    bgm = np.zeros(n); beat = 60 / 170 / 2
    mel = ['A4', 'C5', 'E5', 'A5', 'G5', 'E5', 'C5', 'E5', 'F4', 'A4', 'C5', 'F5', 'E5', 'C5', 'B4', 'G4']
    bass = [110, 110, 87.3, 98]
    i = 0; tt = 3.4
    while tt < 31.0:
        f = N[mel[i % 16]]
        m = (t >= tt) & (t < tt + beat * 0.8); x = t[m] - tt
        bgm[m] += 0.45 * sq(f * x, 0.25) * np.exp(-x * 4)
        if i % 2 == 0:
            fb = bass[(i // 16) % 4]; mb = (t >= tt) & (t < tt + beat * 1.8); xb = t[mb] - tt
            bgm[mb] += 0.5 * (2 * np.abs(2 * ((fb * xb) % 1) - 1) - 1)
        i += 1; tt += beat
    i = 0; tt = 31.2
    for _ in range(40):
        if tt >= T - 0.5: break
        f = N[['C5', 'E5', 'G5', 'E5', 'F5', 'A5', 'G5', 'E5'][i % 8]]; m = (t >= tt) & (t < tt + beat * 1.6); x = t[m] - tt
        bgm[m] += 0.35 * sq(f * x, 0.5) * np.exp(-x * 3); i += 1; tt += beat * 2
    duck = np.ones(n); duck[(t > 29.2) & (t < 31)] = 0.2
    bgm *= duck * np.clip((T - t) / 1.2, 0, 1)
    mix = out + bgm * 0.09; mix = mix / max(1, np.abs(mix).max()) * 0.9
    # 20〜25秒を切り取る
    cut = np.concatenate([mix[:int(20 * SR)], mix[int(25 * SR):]])
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((cut * 32767).astype('<i2').tobytes()); w.close()


# ---------------- render ----------------
def render_part(ep_path, a, b, outp):
    ep = load_episode(ep_path)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{BW_ * SCALE}x{BH_ * SCALE}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(frame(ep, remap(i / FPS)).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg failed')


def render(ep_path, outp):
    ep = load_episode(ep_path)
    nfr = int(TOTAL * FPS); half = nfr // 2
    tmp = tempfile.mkdtemp()
    parts = [os.path.join(tmp, 'p1.mp4'), os.path.join(tmp, 'p2.mp4')]
    procs = [subprocess.Popen([sys.executable, __file__, ep_path, '--part', str(a), str(b), pth])
             for (a, b), pth in zip([(0, half), (half, nfr)], parts)]
    snd = os.path.join(tmp, 'a.wav'); make_sound(ep, snd)
    for pr in procs:
        if pr.wait() != 0: raise SystemExit('render failed')
    lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    v = os.path.join(tmp, 'v.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', v], check=True)
    tmpout = outp + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', v, '-i', snd, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', tmpout], check=True)
    os.replace(tmpout, outp)
    print('done', outp)


def sheet(ep_path, outp):
    ep = load_episode(ep_path)
    ts = [1.0, 2.2, 4.2, 8.0, 10.5, 14.2, 18.8, 26.9, 28.3, 30.2, 33.5]
    ims = [frame(ep, tt).resize((270, 480), Image.NEAREST) for tt in ts]
    cols = 6; rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (270 * cols, 480 * rows))
    for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sh.save(outp); print('sheet', outp)


if __name__ == '__main__':
    epp = sys.argv[1]
    name = os.path.splitext(os.path.basename(epp))[0]
    if len(sys.argv) > 2 and sys.argv[2] == '--part':
        render_part(epp, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif len(sys.argv) > 2 and sys.argv[2] == '--sheet':
        sheet(epp, os.path.join(D, f'sheet_{name}.png'))
    else:
        render(epp, os.path.join(D, 'videos', f'{name}.mp4'))
