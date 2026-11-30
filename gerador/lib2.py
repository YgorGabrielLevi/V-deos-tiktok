# lib2.py — camada "capricho" sobre lib.py: câmera, transições, partículas,
# vinheta, barra de progresso, legendas com pulo, contadores e cartão final.
import math, random, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1

def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3

# ---------- vinheta ----------
def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((d - 0.55) / 0.6, 0, 1) ** 1.6 * 190
    img = np.zeros((H, W, 4), np.uint8); img[..., 3] = a.astype(np.uint8)
    return Image.fromarray(img, "RGBA")
VIGN = _vignette()

# ---------- brilho radial ----------
def radial(r, color, strength=0.8, power=2.0):
    s = int(r * 2)
    yy, xx = np.mgrid[0:s, 0:s].astype(float)
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** power * strength
    img = np.zeros((s, s, 4), np.uint8); img[..., :3] = color; img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")

SPARK = radial(22, (255, 245, 210), 1.0, 2.2)
DUST = radial(10, (255, 255, 255), 0.7, 1.5)

# ---------- partículas ----------
class Particles:
    def __init__(self, n=40, seed=1, color=(255, 255, 255), up=-18, size=(0.4, 1.4), area=(0, 0, W, H)):
        rnd = random.Random(seed)
        self.p = [(rnd.uniform(area[0], area[2]), rnd.uniform(area[1], area[3]), rnd.uniform(*size),
                   rnd.uniform(0, 6.28), rnd.uniform(0.5, 1.5)) for _ in range(n)]
        self.spr = radial(12, color, 0.9, 1.6); self.up = up; self.area = area
    def draw(self, im, T, alpha=1.0):
        x0, y0, x1, y1 = self.area; h = y1 - y0
        for x, y, s, ph, sp in self.p:
            yy = y0 + (y - y0 + self.up * sp * T) % h
            xx = x + 18 * math.sin(T * 0.6 * sp + ph)
            a = alpha * (0.45 + 0.55 * math.sin(T * 1.7 * sp + ph) ** 2)
            paste_c(im, self.spr, xx, yy, a, s)

def sparkle(im, x, y, T, ph=0.0, size=1.0):
    k = math.sin(T * 3 + ph) ** 8
    if k < 0.05: return
    paste_c(im, SPARK, x, y, k, size * (0.6 + 0.6 * k))
    d = ImageDraw.Draw(im); L = 30 * size * k
    d.line([x - L, y, x + L, y], fill=(255, 250, 230), width=3); d.line([x, y - L, x, y + L], fill=(255, 250, 230), width=3)

# ---------- câmera ----------
def camera(im, zoom=1.0, cx=W / 2, cy=H / 2, rot=0.0):
    """zoom>1 aproxima em (cx, cy)."""
    if abs(zoom - 1) < 1e-3 and abs(cx - W / 2) < 0.5 and abs(cy - H / 2) < 0.5: return im
    s = 1 / zoom
    # mapeia saída (x,y) -> entrada
    a, b, c = s, 0, cx - s * W / 2
    d_, e, f = 0, s, cy - s * H / 2
    return im.transform(im.size, Image.AFFINE, (a, b, c, d_, e, f), resample=Image.BILINEAR)

# ---------- UI ----------
def progress(im, T, DUR, col=(255, 210, 40)):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=(0, 0, 0, 140))
    w = int(W * clamp(T / DUR))
    d.rectangle([0, 0, w, 14], fill=col)
    paste_c(im, SPARK, w, 7, 0.9, 0.9)

def title2(im, text, T):
    d = ImageDraw.Draw(im)
    sz = 56
    while sz > 34 and d.textlength(text, font=font(sz)) > W - 160: sz -= 2
    f = font(sz)
    tw = d.textlength(text, font=f)
    pw, ph = tw + 70, 96
    lay = Image.new("RGBA", (int(pw) + 10, ph + 10), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle([5, 5, 5 + pw, 5 + ph], 30, fill=(10, 10, 20, 170), outline=(255, 210, 40, 200), width=4)
    dl.text((5 + pw / 2, 5 + ph / 2), text, font=f, fill=(255, 255, 255), anchor="mm")
    im.alpha_composite(lay, (int(W / 2 - lay.width / 2), 70))

def caption2(im, words, times, T, hide=False):
    """legenda palavra por palavra: blocos de 3, palavra atual em amarelo com 'pulo'."""
    idx = bisect.bisect_right(times, T) - 1
    if idx < 0 or hide or T - times[idx] > 1.2: return
    n = 3; start = (idx // n) * n
    chunk = words[start:start + n]
    f = font(86)
    d = ImageDraw.Draw(im)
    sp = d.textlength(" ", font=f) + 30
    widths = [d.textlength(w.upper(), font=f) * (1.12 if start + i == idx else 1.0) for i, (w, _) in enumerate(chunk)]
    lines = [[]]; cur = 0
    for i, wd in enumerate(widths):
        if lines[-1] and cur + sp + wd > W - 150: lines.append([]); cur = 0
        cur += (sp if lines[-1] else 0) + wd; lines[-1].append(i)
    y0 = 1580 - (len(lines) - 1) * 56
    for li, line in enumerate(lines):
        lw = sum(widths[i] for i in line) + sp * (len(line) - 1)
        x = W / 2 - lw / 2; y = y0 + li * 112
        for i in line:
            w, hl = chunk[i]; gi = start + i
            if gi > idx:  # ainda não falada: fraca
                col = (255, 255, 255, 110)
                d.text((x, y), w.upper(), font=f, fill=col, anchor="lm", stroke_width=8, stroke_fill=(0, 0, 0, 120))
            elif gi == idx:
                k = clamp((T - times[gi]) / 0.18)
                sc = 0.8 + 0.4 * ease_out_back(k) - 0.2 * k if k < 1 else 1.0
                sc = max(sc, 0.8) * 1.12
                lay = Image.new("RGBA", (int(widths[i] * 1.5) + 60, 200), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.text((lay.width / 2, 100), w.upper(), font=f, fill=HL, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
                paste_c(im, lay, x + widths[i] / 2, y - 8 * (1 - k), 1.0, sc)
            else:
                col = HL if hl else (255, 255, 255)
                d.text((x, y), w.upper(), font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            x += widths[i] + sp

def counter(im, T, t0, value, fmt, x, y, sz=150, dur=1.2, col=HL, suffix="", prefix=""):
    k = (T - t0) / dur
    if k < 0: return
    v = value * ease_out(k)
    s = prefix + fmt(v) + suffix
    pop = 1 + 0.12 * math.sin(clamp(k) * math.pi) if k < 1 else 1 + 0.015 * math.sin(T * 5)
    f = font(sz)
    d0 = ImageDraw.Draw(im); tw = d0.textlength(s, font=f)
    lay = Image.new("RGBA", (int(tw) + 80, int(sz * 1.6)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.text((lay.width / 2, lay.height / 2), s, font=f, fill=col, anchor="mm", stroke_width=max(6, sz // 14), stroke_fill=(0, 0, 0))
    glw = lay.filter(ImageFilter.GaussianBlur(12)) if k < 1.3 else None
    if glw is not None: paste_c(im, glw, x, y, 0.6 * clamp(1.3 - k), pop * 1.05)
    paste_c(im, lay, x, y, clamp(k * 4), pop)

def br(v, dec=0):
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def cta_card(im, T, t0, word):
    k = ease_out_back(clamp((T - t0) / 0.5))
    if T < t0: return
    cw, ch = 880, 340
    lay = Image.new("RGBA", (cw + 60, ch + 60), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle([30, 36, 30 + cw, 36 + ch], 46, fill=(0, 0, 0, 120))
    dl.rounded_rectangle([30, 30, 30 + cw, 30 + ch], 46, fill=(255, 210, 40), outline=(255, 255, 255), width=7)
    if word:   # formato antigo: COMENTE "PALAVRA"
        dl.text((30 + cw / 2, 30 + ch * 0.30), "COMENTE", font=font(84), fill=(20, 20, 20), anchor="mm")
        dl.text((30 + cw / 2, 30 + ch * 0.68), f"“{word}”", font=font(128), fill=(20, 20, 20), anchor="mm")
    else:      # desde 30/11: pergunta qual o próximo tema
        dl.text((30 + cw / 2, 30 + ch * 0.32), "COMENTA O", font=font(96), fill=(20, 20, 20), anchor="mm")
        dl.text((30 + cw / 2, 30 + ch * 0.70), "PRÓXIMO TEMA!", font=font(104), fill=(20, 20, 20), anchor="mm")
    pul = 1 + 0.035 * math.sin(T * 6)
    paste_c(im, lay, W / 2, 1180, clamp((T - t0) / 0.25), max(0.05, k) * pul)
    for i in range(10):
        a = i * 0.63 + T * 0.8
        sparkle(im, W / 2 + 500 * math.cos(a), 1180 + 230 * math.sin(a), T, i * 1.3, 1.1)

def flash_in(im, T, t0, i):
    """transição: punch de zoom + flash branco nos primeiros 0,3 s da cena."""
    if i == 0 or T - t0 > 0.32: return im
    k = (T - t0) / 0.32
    im = camera(im, 1 + 0.10 * (1 - ease_out(k)))
    a = int(230 * (1 - k) ** 2)
    im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, a)))
    return im

def labels2(im, T, items, y0=1130, gap=125):
    for i, (txt, kind, t0) in enumerate(items):
        pill(im, txt, W / 2, y0 + i * gap, kind, clamp((T - t0) / 0.35))

def text_c(d, xy, s, sz, col=(255, 255, 255), stroke=6):
    d.text(xy, s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))

# ---------- legenda v3 (estilo CapCut, sincronizada pela transcrição) ----------
# Usa os tempos exatos de início/fim de cada palavra (align_stt.py -> words[i]['t'], ['e']).
# Frases de até 3 palavras, quebradas na pontuação e nas pausas; a palavra falada
# ganha uma caixa amarela com "pulo"; palavras-chave (*palavra*) ficam amarelas;
# todas com contorno grosso e sombra.
CAP_Y = 1560
_GROUPS = {}
def _groups(words):
    k = id(words)
    if k in _GROUPS: return _GROUPS[k]
    f = font(92); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    gs = []; cur = []
    for i, w in enumerate(words):
        if cur:
            prev = words[cur[-1]]
            width = sum(d.textlength(words[j]['w'].upper(), font=f) for j in cur + [i]) + 40 * len(cur)
            hard = prev['w'][-1:] in '.,?!:;' or w['t'] - prev['e'] > 0.3
            if hard or len(cur) >= 3 or width > W - 170:
                # não termina a frase num artigo/preposição solto ("o", "de", "e"...)
                if not hard and len(cur) > 1 and len(prev['w']) <= 2:
                    gs.append(cur[:-1]); cur = [cur[-1]]
                else:
                    gs.append(cur); cur = []
        cur.append(i)
    if cur: gs.append(cur)
    _GROUPS[k] = gs
    return gs

def caption3(im, words, T, hide=False):
    if hide: return
    gs = _groups(words)
    starts = [words[g[0]]['t'] for g in gs]
    gi = bisect.bisect_right(starts, T + 0.04) - 1
    if gi < 0: return
    g = gs[gi]
    if T > words[g[-1]]['e'] + 0.45: return
    f = font(92)
    d0 = ImageDraw.Draw(im)
    toks = [words[j]['w'].upper() for j in g]
    wid = [d0.textlength(t, font=f) for t in toks]
    gap = 34
    lines = [[]]; cw = 0
    for k, wd in enumerate(wid):
        if lines[-1] and cw + gap + wd > W - 160: lines.append([]); cw = 0
        cw += (gap if lines[-1] else 0) + wd; lines[-1].append(k)
    LH = 128
    lay = Image.new("RGBA", (W, LH * len(lines) + 80), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    shadow = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    cur = -1
    for k, j in enumerate(g):
        if words[j]['t'] <= T + 0.02: cur = k
    boxes = []
    for li, line in enumerate(lines):
        lw = sum(wid[k] for k in line) + gap * (len(line) - 1)
        x = W / 2 - lw / 2; y = 40 + li * LH + LH / 2
        for k in line:
            j = g[k]; t = toks[k]
            if k == cur:
                boxes.append((x, y, wid[k], t, words[j]['h'], T - words[j]['t']))
            else:
                col = HL if words[j]['h'] else (255, 255, 255)
                ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 200), anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0, 200))
                dl.text((x, y), t, font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            x += wid[k] + gap
    # palavra atual: caixa colorida com pulo
    for x, y, wd, t, hl, age in boxes:
        k = clamp(age / 0.13)
        sc = 0.88 + 0.12 * ease_out_back(k, 3.0)
        bw, bh = (wd + 40) * sc, 118 * sc
        cx = x + wd / 2
        ds.rounded_rectangle([cx - bw / 2 + 6, y - bh / 2 + 8, cx + bw / 2 + 6, y + bh / 2 + 8], int(26 * sc), fill=(0, 0, 0, 170))
        box_col = (80, 220, 120) if hl else HL
        dl.rounded_rectangle([cx - bw / 2, y - bh / 2, cx + bw / 2, y + bh / 2], int(26 * sc), fill=box_col, outline=(0, 0, 0), width=6)
        fz = font(max(20, int(92 * sc)))
        dl.text((cx, y + 2), t, font=fz, fill=(15, 12, 20), anchor="mm")
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    # entrada da frase: sobe e cresce um pouco
    e = clamp((T - starts[gi]) / 0.12)
    sc = 0.9 + 0.1 * ease_out_back(e)
    out = Image.alpha_composite(shadow, lay)
    paste_c(im, out, W / 2, CAP_Y + 14 * (1 - e), clamp(e * 3), sc)
