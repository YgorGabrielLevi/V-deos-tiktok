import math, json
import numpy as np
from PIL import Image, ImageDraw
from lib import *

A = json.load(open('/home/claude/lua/align.json'))
WORDS = A['words']; SC = A['scenes']; DUR = A['dur']

def wt(pi, word, occ=0):
    """global time of the occ-th word in paragraph pi starting with `word`"""
    k = 0
    for w in WORDS:
        if w['p'] == pi and w['w'].lower().strip('.,"?!').startswith(word.lower()):
            if k == occ: return w['t']
            k += 1
    raise KeyError((pi, word))

BG_SPACE = make_bg((6, 8, 28), (18, 10, 40))
BG_NIGHT = make_bg((2, 3, 10), (10, 12, 25))
BG_SEA = make_bg((8, 25, 55), (5, 12, 30))
BG_WARM = make_bg((40, 12, 20), (12, 8, 30))

EARTH = sphere(200, None, kind="earth", seed=3, light=(-0.6, -0.4))
EARTH_S = sphere(140, None, kind="earth", seed=3, light=(-0.6, -0.4))
MOON = sphere(70, (205, 205, 200), kind="moon", seed=5, light=(-0.6, -0.4))
MOON_B = sphere(120, (215, 215, 210), kind="moon", seed=5, light=(-0.5, -0.5))
SUN = sphere(150, (255, 200, 60), kind="flat", shade=0.25, light=(0, 0))
EGLOW = glow(200, (80, 150, 255), 0.35)
EGLOW_S = glow(140, (80, 150, 255), 0.35)
MGLOW = glow(70, (230, 230, 255), 0.25)
SGLOW = glow(150, (255, 170, 40), 0.7)

CX, CY = 540, 720

def dashed_circle(d, cx, cy, r, col, n=60, w=4):
    for i in range(n):
        if i % 2: continue
        a0 = 360 * i / n; a1 = 360 * (i + 1) / n
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=col, width=w)

def text_c(d, xy, s, sz, col=(255, 255, 255), stroke=6):
    d.text(xy, s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))

def labels(im, T, items, y0=1130, gap=125):
    for i, (txt, kind, t0) in enumerate(items):
        pill(im, txt, W / 2, y0 + i * gap, kind, clamp((T - t0) / 0.35))

# ---------------- scenes: draw(im, T) with T global time ----------------
def s1(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T)
    t_some = wt(0, 'some')
    paste_c(im, EGLOW, CX - 150, CY + 60); paste_c(im, EARTH_S, CX - 150, CY + 60)
    ang = -0.5 + T * 0.12
    mx, my = CX + 270 + 20 * math.cos(T), CY - 200 + 15 * math.sin(T)
    fade = 1 - clamp((T - t_some) / 0.6)
    d.line([CX - 150, CY + 60, mx, my], fill=(255, 255, 255), width=3)
    if fade > 0:
        paste_c(im, MGLOW, mx, my, fade); paste_c(im, MOON, mx, my, fade, scale=0.8 + 0.2 * fade)
    else:
        dashed_circle(d, mx, my, 56, (255, 255, 255))
        text_c(d, (mx, my), "?", 80)
    k = clamp((T - wt(0, 'quatrocentos')) / 0.4)
    if k > 0:
        text_c(d, ((CX - 150 + mx) / 2 + 40, (CY + 60 + my) / 2 - 40), "384.000 km", int(64 * (0.6 + 0.4 * ease(k))), HL)
    labels(im, T, [("Distância Terra–Lua", "w", wt(0, 'quatrocentos') + 0.3), ("A Lua some", "r", t_some)])

def s2(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T)
    paste_c(im, EGLOW, CX, CY); paste_c(im, EARTH, CX, CY)
    dashed_circle(d, CX, CY, 340, (255, 255, 255, 120), n=90, w=3)
    a = T * 0.5
    mx, my = CX + 340 * math.cos(a), CY + 340 * math.sin(a) * 0.98
    dashed_circle(d, mx, my, 55, (255, 255, 255))
    text_c(d, (mx, my), "?", 70)
    labels(im, T, [("Hipótese", "w", SC[1] + 0.4), ("Primeiro sinal: o céu", "w", wt(1, 'céu'))])

def hills(d, base=1040):
    pts = [(0, base)]
    for x in range(0, W + 41, 40):
        y = base - 120 - 60 * math.sin(x / 170) - 35 * math.sin(x / 61 + 1)
        pts.append((x, y))
    pts.append((W, base)); d.polygon(pts, fill=(16, 20, 34))
    d.rectangle([0, base, W, 1120], fill=(16, 20, 34))

def s3(im, T):
    d = ImageDraw.Draw(im)
    dark = clamp((T - SC[2]) / 3)
    # remaining dim moonlight fades away
    draw_stars(d, T, 0.6 + 0.4 * dark, ymax=900)
    if dark < 1:
        paste_c(im, MGLOW, 800, 380, 1 - dark, 1.6); paste_c(im, MOON, 800, 380, 1 - dark)
    else:
        dashed_circle(d, 800, 380, 70, (255, 255, 255, 90))
    hills(d)
    # animal eyes looking around
    for i, (ex, ey) in enumerate([(250, 960), (720, 990)]):
        blink = (math.sin(T * 1.7 + i * 2) > 0.95)
        if T > wt(2, 'animais') and not blink:
            dx = 6 * math.sin(T * 2 + i)
            for o in (-16, 16):
                d.ellipse([ex + o - 9 + dx, ey - 9, ex + o + 9 + dx, ey + 9], fill=(250, 220, 60))
    labels(im, T, [("Noites muito mais escuras", "r", wt(2, 'escuras')), ("Animais perdidos", "r", wt(2, 'animais'))])

def s4(im, T):
    d = ImageDraw.Draw(im)
    t_sem = wt(3, 'sem')
    k = ease((T - t_sem) / 2.0)
    amp = lerp(150, 60, k)
    level = 760 + amp * math.sin(T * 1.6)
    # beach slope
    d.polygon([(0, 1050), (W, 1050), (W, 560), (620, 860), (0, 1050)], fill=(190, 160, 100))
    # water
    pts = [(0, 1050)]
    for x in range(0, W + 1, 20):
        pts.append((x, level + 10 * math.sin(x / 50 + T * 3)))
    pts.append((W, 1050))
    wl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(wl).polygon(pts, fill=(40, 120, 220, 200))
    im.alpha_composite(wl)
    d = ImageDraw.Draw(im)
    # gauge
    gx = 110
    d.rectangle([gx - 14, 420, gx + 14, 1040], fill=(240, 240, 240))
    for yy in range(440, 1040, 60): d.line([gx - 30, yy, gx + 30, yy], fill=(240, 240, 240), width=4)
    d.ellipse([gx - 24, level - 24, gx + 24, level + 24], fill=HL)
    # moon/sun icons at top
    t_sol = wt(3, 'sol')
    if k < 1: paste_c(im, MOON, 860, 330, 1 - k, 0.9)
    if T > t_sol - 0.5: paste_c(im, SGLOW, 330, 320, clamp((T - t_sol + 0.5) / 0.5), 0.45); paste_c(im, SUN, 330, 320, clamp((T - t_sol + 0.5) / 0.5), 0.45)
    labels(im, T, [("Só sobra a maré do Sol", "w", t_sol), ("Marés com menos da metade", "r", wt(3, 'menos'))])

def crab(d, x, y, s, T, ph):
    lift = 6 * math.sin(T * 6 + ph)
    c = (225, 70, 50)
    for i in (-1, 1):
        for j in range(3):
            d.line([x + i * 20 * s, y + (j - 1) * 10 * s, x + i * 50 * s, y + (j - 1) * 18 * s + 15 * s], fill=c, width=int(7 * s))
        d.ellipse([x + i * 55 * s - 16 * s, y - 50 * s - lift, x + i * 55 * s + 16 * s, y - 20 * s - lift], fill=c)
    d.ellipse([x - 40 * s, y - 25 * s, x + 40 * s, y + 25 * s], fill=c)
    for i in (-1, 1): d.ellipse([x + i * 14 * s - 7 * s, y - 38 * s, x + i * 14 * s + 7 * s, y - 24 * s], fill=(20, 20, 20))

def coral(d, x, y, col, T):
    for i, a in enumerate((-0.6, -0.2, 0.25, 0.6)):
        sw = 0.05 * math.sin(T * 2 + i)
        L = 120 + 30 * (i % 2)
        ex, ey = x + L * math.sin(a + sw), y - L * math.cos(a + sw)
        d.line([x, y, ex, ey], fill=col, width=22); d.ellipse([ex - 18, ey - 18, ex + 18, ey + 18], fill=col)

def s5(im, T):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 430, W, 760], fill=(30, 110, 200))
    for x in range(0, W, 80):
        yy = 760 + 8 * math.sin(x / 40 + T * 2)
        d.ellipse([x - 50, yy - 18, x + 50, yy + 18], fill=(230, 240, 250))
    d.rectangle([0, 770, W, 1060], fill=(215, 185, 120))
    # sea life
    coral(d, 230, 700, (255, 110, 150), T); coral(d, 850, 720, (255, 160, 60), T)
    fx = (T * 120) % (W + 200) - 100
    d.polygon([(fx, 560), (fx - 60, 530), (fx - 60, 590)], fill=(255, 200, 60)); d.ellipse([fx - 10, 535, fx + 60, 585], fill=(255, 200, 60))
    crab(d, 330 + 30 * math.sin(T), 900, 1.1, T, 0); crab(d, 760 - 30 * math.sin(T * 0.8), 960, 0.9, T, 1.5)
    k = clamp((T - wt(4, 'ecossistemas')) / 0.8)
    if k > 0:
        ov = Image.new("RGBA", im.size, (60, 10, 10, int(90 * k))); im.alpha_composite(ov)
    labels(im, T, [("Vida no litoral afetada", "r", wt(4, 'caranguejos')), ("Ecossistemas inteiros mudam", "r", wt(4, 'ecossistemas'))])

def axis_earth(im, T, ang_deg, earth=EARTH, glw=EGLOW, cx=CX, cy=CY, r=200):
    paste_c(im, glw, cx, cy); paste_c(im, earth, cx, cy)
    d = ImageDraw.Draw(im)
    a = math.radians(ang_deg); L = r + 110
    d.line([cx - L * math.sin(a), cy + L * math.cos(a), cx + L * math.sin(a), cy - L * math.cos(a)], fill=(255, 255, 255), width=8)
    return d

def anchor(d, x, y, s, col):
    d.ellipse([x - 18 * s, y - 80 * s, x + 18 * s, y - 44 * s], outline=col, width=int(8 * s))
    d.line([x, y - 44 * s, x, y + 40 * s], fill=col, width=int(10 * s))
    d.line([x - 35 * s, y - 20 * s, x + 35 * s, y - 20 * s], fill=col, width=int(10 * s))
    d.arc([x - 60 * s, y - 20 * s, x + 60 * s, y + 60 * s], 20, 160, fill=col, width=int(10 * s))

def s6(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T)
    t_sem = wt(5, 'sem')
    w = ease((T - t_sem) / 2)
    ang = 23.5 + w * 28 * math.sin((T - t_sem) * 1.8)
    d = axis_earth(im, T, ang)
    text_c(d, (CX + 230, CY - 260), f"{ang:.0f}°", 64, HL)
    ta = wt(5, 'âncora')
    if T > ta - 0.3:
        al = clamp((T - ta + 0.3) / 0.4) * (1 - w)
        if al > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); anchor(ImageDraw.Draw(lay), 860, 460, 1.4, (120, 230, 140, int(255 * al)))
            im.alpha_composite(lay); paste_c(im, MOON, 860, 300, al, 0.7)
    labels(im, T, [("Lua = âncora do eixo", "g", ta), ("O eixo pode balançar", "r", wt(5, 'balançar'))])

def thermo(d, x, y, frac, col, label):
    d.rounded_rectangle([x - 26, y - 260, x + 26, y + 20], 26, fill=(230, 230, 230))
    d.ellipse([x - 48, y - 10, x + 48, y + 86], fill=col)
    d.rounded_rectangle([x - 14, y - 20 - 230 * frac, x + 14, y + 20], 14, fill=col)
    text_c(d, (x, y + 150), label, 40)

def s7(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T, 0.5)
    paste_c(im, SGLOW, 120, 380, 1, 0.7); paste_c(im, SUN, 120, 380, 1, 0.7)
    t_osc = wt(6, 'oscilando')
    w = ease((T - t_osc) / 1.5)
    ang = 23.5 + w * 22 * math.sin((T - t_osc) * 1.6)
    d = axis_earth(im, T, ang, EARTH_S, EGLOW_S, cx=470, cy=640, r=140)
    k = ease((T - wt(6, 'extremos')) / 1.2)
    thermo(d, 760, 640, lerp(0.55, 1.0, k) + 0.02 * math.sin(T * 5), (240, 60, 50), "VERÃO")
    thermo(d, 990, 640, lerp(0.45, 0.05, k), (70, 150, 255), "INVERNO")
    labels(im, T, [("Inclinação = estações", "w", wt(6, 'estações')), ("Verões e invernos extremos", "r", wt(6, 'extremos'))])

def s8(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T, 0.6)
    r = 250; cx, cy = CX, CY - 20
    d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=(40, 50, 90))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 245))
    for i in range(24):
        a = 2 * math.pi * i / 24
        l = 40 if i % 6 == 0 else 20
        d.line([cx + (r - 10) * math.sin(a), cy - (r - 10) * math.cos(a), cx + (r - 10 - l) * math.sin(a), cy - (r - 10 - l) * math.cos(a)], fill=(30, 30, 40), width=8 if i % 6 == 0 else 4)
    a = T * 1.2
    d.line([cx, cy, cx + 230 * math.sin(a), cy - 230 * math.cos(a)], fill=(220, 50, 50), width=10)
    d.line([cx, cy, cx + 150 * math.sin(a / 24), cy - 150 * math.cos(a / 24)], fill=(30, 30, 40), width=16)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(30, 30, 40))
    k = clamp((T - wt(7, 'vinte')) / 0.4)
    if k > 0: text_c(d, (cx, cy + r + 75), "24h", int(110 * (0.6 + 0.4 * ease(k))), HL, 8)
    labels(im, T, [("A Lua freia a Terra", "w", wt(7, 'freia')), ("Dia fixo em 24 horas", "w", wt(7, 'vinte'))], y0=1150)

def s9(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T, 0.4)
    paste_c(im, SGLOW, CX, CY, 1, 1.15); paste_c(im, SUN, CX, CY, 1, 1.15)
    # ghost moon passing but never covering
    x = CX - 500 + ((T - SC[8]) * 140) % 1000
    dashed_circle(d, x, CY, 170, (255, 255, 255), n=70, w=5)
    k = ease((T - wt(8, 'eclipse')) / 0.4)
    if k > 0:
        L = 250 * k; c = (240, 60, 60)
        d.line([CX - L, CY - L, CX + L, CY + L], fill=c, width=30); d.line([CX - L, CY + L, CX + L, CY - L], fill=c, width=30)
    labels(im, T, [("Fim dos eclipses", "r", wt(8, 'eclipse')), ("Sem dia virando noite", "w", wt(8, 'virando'))])

def s10(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T)
    paste_c(im, EGLOW_S, 240, CY); paste_c(im, EARTH_S, 240, CY)
    p = (T - SC[9]) / 10
    mx = 760 + 70 * p
    paste_c(im, MGLOW, mx, CY - 40); paste_c(im, MOON, mx, CY - 40)
    k = clamp((T - wt(9, 'quatro')) / 0.4)
    if k > 0:
        y = CY + 70
        d.rounded_rectangle([600, y, 1000, y + 70], 10, fill=(230, 200, 90))
        for i in range(21):
            xx = 610 + i * 19; d.line([xx, y, xx, y + (35 if i % 5 == 0 else 18)], fill=(40, 30, 10), width=4)
        text_c(d, (800, y + 130), "+4 cm por ano", int(64 * (0.6 + 0.4 * ease(k))), HL)
    labels(im, T, [("A Lua não vai sumir", "g", wt(9, 'sumir')), ("Se afasta 4 cm por ano", "w", wt(9, 'quatro')), ("Sem perigo", "g", wt(9, 'unha'))], y0=1080, gap=115)

def s11(im, T):
    d = ImageDraw.Draw(im); draw_stars(d, T)
    paste_c(im, EGLOW, CX, CY - 40); paste_c(im, EARTH, CX, CY - 40)
    a = T * 0.6
    mx, my = CX + 330 * math.cos(a), CY - 40 + 120 * math.sin(a)
    if math.sin(a) < 0:  # behind
        pass
    paste_c(im, MGLOW, mx, my); paste_c(im, MOON, mx, my, 1, 0.9 + 0.1 * math.sin(a))
    tq = wt(10, 'quer')
    k = ease((T - tq) / 0.45)
    if k > 0:
        cw, ch = 860, 300
        lay = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([20, 20, 20 + cw, 20 + ch], 40, fill=(255, 210, 40), outline=(255, 255, 255), width=6)
        dl.text((20 + cw / 2, 20 + ch * 0.32), "COMENTE", font=font(80), fill=(20, 20, 20), anchor="mm")
        dl.text((20 + cw / 2, 20 + ch * 0.68), "“LUA”", font=font(120), fill=(20, 20, 20), anchor="mm")
        pul = 1 + 0.03 * math.sin(T * 6)
        paste_c(im, lay, W / 2, 1130, k, (0.6 + 0.4 * k) * pul)

SCENES = [(s1, BG_SPACE), (s2, BG_SPACE), (s3, BG_NIGHT), (s4, BG_SEA), (s5, BG_SEA), (s6, BG_SPACE),
          (s7, BG_WARM), (s8, BG_SPACE), (s9, BG_SPACE), (s10, BG_SPACE), (s11, BG_SPACE)]

WL = [(w['w'], w['h']) for w in WORDS]
WT = [w['t'] for w in WORDS]
import bisect
def frame(i, T):
    fn, bg = SCENES[i]
    im = Image.fromarray(bg).convert("RGBA")
    fn(im, T)
    title(im, "E SE A LUA SUMISSE?")
    # captions: hide during the CTA card
    idx = bisect.bisect_right(WT, T) - 1
    if idx >= 0 and T - WT[idx] < 1.2 and not (i == 10 and T > wt(10, 'quer')):
        caption(im, WL, idx)
    # fade in from black at scene start
    t0 = SC[i]
    if i > 0 and T - t0 < 0.2:
        a = 1 - (T - t0) / 0.2
        im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(200 * a))))
    return im.convert("RGB")
