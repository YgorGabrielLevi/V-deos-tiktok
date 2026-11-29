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
    f = font(56)
    d = ImageDraw.Draw(im)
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
    dl.text((30 + cw / 2, 30 + ch * 0.30), "COMENTE", font=font(84), fill=(20, 20, 20), anchor="mm")
    dl.text((30 + cw / 2, 30 + ch * 0.68), f"“{word}”", font=font(128), fill=(20, 20, 20), anchor="mm")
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
