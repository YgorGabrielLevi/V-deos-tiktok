# fx.py — efeitos "ricos" para as cenas: texturas procedurais, lava animada, paredes de rocha
# com parallax, linhas de velocidade, detritos com motion blur, calor ondulante, medidor lateral
# e o mascote com pose (giro, squash & stretch, tremor).
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib2 import W, H, font, clamp, ease, ease_out, ease_out_back, lerp, paste_c, radial, HL
from mascot import mascot

# marcas sonoras: as funções abaixo registram o que aparece na tela e o engine.film_soundtrack
# transforma em efeitos (vento, ronco, impacto, tique-taque...)
SFX_MARKS = []
def mark(kind, T): SFX_MARKS.append((kind, round(T, 2)))

# ---------- ruído fractal (fbm) tileável ----------
def fbm(h, w, octaves=5, seed=0, base=8):
    rng = np.random.default_rng(seed); out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((n + 1, n + 1)); g[-1, :] = g[0, :]; g[:, -1] = g[:, 0]
        yi = np.linspace(0, n, h, endpoint=False); xi = np.linspace(0, n, w, endpoint=False)
        y0 = yi.astype(int); x0 = xi.astype(int); fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        tot += amp; amp *= 0.5
    return out / tot

def colormap(v, stops):
    """v em [0,1] -> RGB por paradas [(pos, (r,g,b)), ...]"""
    v = np.clip(v, 0, 1); out = np.zeros(v.shape + (3,))
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        m = (v >= p0) & (v <= p1); t = ((v - p0) / max(1e-6, p1 - p0))[..., None]
        out[m] = (np.array(c0) * (1 - t) + np.array(c1) * t)[m]
    return out

# ---------- parede de rocha em camadas (tira vertical tileável) ----------
def rock_strip(w, h, seed, dark=1.0, tint=(1.0, 1.0, 1.0)):
    n = fbm(h, w, 5, seed, base=6)
    strata = 0.5 + 0.5 * np.sin(np.linspace(0, 2 * math.pi * 9, h))[:, None] * 0.35
    v = np.clip(n * 0.75 + strata * 0.35, 0, 1)
    col = colormap(v, [(0, (40, 24, 18)), (0.35, (92, 58, 40)), (0.55, (130, 86, 58)), (0.75, (165, 118, 80)), (1, (205, 160, 112))])
    cracks = fbm(h, w, 3, seed + 7, base=14)
    col *= (1 - 0.55 * (np.abs(cracks - 0.5) < 0.012))[..., None]
    col *= np.array(tint) * dark
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")

def scroll_paste(im, strip, x, off, alpha=1.0, edge_shade=None):
    """cola a tira em x repetindo na vertical, deslocada por off pixels (rolando para cima)."""
    h = strip.height; o = int(off) % h
    y = -o
    while y < H:
        im.alpha_composite(strip, (int(x), int(y))) if alpha >= 0.999 else paste_c(im, strip, x + strip.width / 2, y + h / 2, alpha)
        y += h

# ---------- lava animada ----------
_LAVA = {}
def lava_disc(r, T, seed=3):
    mark("rumble", T)
    key = (r, seed)
    if key not in _LAVA:
        s = 2 * r
        _LAVA[key] = (fbm(s, s, 5, seed, base=5), fbm(s, s, 4, seed + 1, base=9))
    n1, n2 = _LAVA[key]; s = 2 * r
    sh = int(T * 18) % s; sh2 = int(T * 31) % s
    v = 0.6 * np.roll(n1, sh, axis=1) + 0.4 * np.roll(n2, -sh2, axis=0)
    v = 0.5 + 0.5 * np.sin(v * 9 + T * 1.6)
    col = colormap(v, [(0, (120, 20, 8)), (0.4, (220, 70, 15)), (0.7, (255, 160, 40)), (0.9, (255, 235, 140)), (1, (255, 255, 230))])
    yy, xx = np.mgrid[0:s, 0:s]; d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    shade = (0.55 + 0.45 * np.clip(1 - d ** 2, 0, 1) ** 0.5)
    col *= shade[..., None]
    a = (np.clip((1 - d) * r / 2, 0, 1) * 255).astype(np.uint8)
    img = np.dstack([np.clip(col, 0, 255).astype(np.uint8), a])
    return Image.fromarray(img, "RGBA")

# ---------- calor ondulante (desloca linhas) ----------
def heat_haze(im, T, y0=0, y1=H, amp=6, k=0.035):
    a = np.asarray(im).copy(); seg = a[y0:y1]
    rows = np.arange(seg.shape[0])
    sh = (amp * np.sin(rows * k + T * 7) * np.sin(rows * 0.011 + T * 2)).astype(int)
    for v in np.unique(sh):
        m = sh == v
        if v: seg[m] = np.roll(seg[m], v, axis=1)
    a[y0:y1] = seg
    return Image.fromarray(a, "RGBA")

# ---------- linhas de velocidade e detritos ----------
def speed_lines(im, T, n=26, speed=1.0, x0=200, x1=880, col=(255, 255, 255), seed=5, up=True):
    mark("wind", T)
    d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for j in range(n):
        x = rnd.uniform(x0, x1); L = rnd.uniform(120, 420) * speed; v = rnd.uniform(1400, 2600) * speed
        y = (rnd.uniform(0, H + 600) - T * v * (1 if up else -1)) % (H + 600) - 300
        a = int(rnd.uniform(60, 170)); w = rnd.choice([2, 3, 4])
        d.line([x, y, x, y + L], fill=col + (a,), width=w)

_DEB = {}
def debris(im, T, n=10, speed=1.0, seed=8, blur=True, size=(30, 90), xs=None):
    rnd = random.Random(seed)
    for j in range(n):
        s = int(rnd.uniform(*size)); key = (seed, j, s)
        if key not in _DEB:
            lay = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            pts = [(s + s * 0.8 * math.cos(a) * rnd.uniform(0.6, 1), s + s * 0.8 * math.sin(a) * rnd.uniform(0.6, 1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
            c = rnd.choice([(110, 72, 50), (140, 95, 65), (80, 52, 38)])
            d.polygon(pts, fill=c + (255,)); d.polygon(pts[:3] + [(s, s)], fill=tuple(min(255, v + 40) for v in c) + (255,))
            if blur: lay = lay.resize((s * 2, s * 5)).filter(ImageFilter.GaussianBlur(3))
            _DEB[key] = lay
        x = rnd.uniform(*(xs or (60, W - 60))); v = rnd.uniform(900, 2200) * speed
        y = (rnd.uniform(0, H + 800) - T * v) % (H + 800) - 400
        paste_c(im, _DEB[key], x, y, 0.95)

# ---------- medidor lateral (profundidade, temperatura...) ----------
def gauge(im, T, frac, label, value_txt, x=990, y0=420, y1=1330, col=HL, marks=()):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 16, y0, x + 16, y1], 16, fill=(10, 8, 20, 170), outline=(255, 255, 255, 90), width=3)
    yy = y0 + (y1 - y0) * clamp(frac)
    d.rounded_rectangle([x - 10, y0 + 6, x + 10, max(y0 + 12, yy)], 10, fill=col)
    for fy, name in marks:
        my = y0 + (y1 - y0) * fy
        d.line([x - 28, my, x - 18, my], fill=(255, 255, 255, 160), width=3)
        d.text((x - 36, my), name, font=font(30), fill=(255, 255, 255, 200), anchor="rm", stroke_width=4, stroke_fill=(0, 0, 0))
    paste_c(im, radial(40, col, 0.9, 1.6), x, yy, 0.9)
    d.ellipse([x - 20, yy - 20, x + 20, yy + 20], fill=(255, 255, 255), outline=col, width=6)
    d.text((x, y0 - 50), label, font=font(30), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((x - 40, yy), value_txt, font=font(44), fill=col, anchor="rm", stroke_width=6, stroke_fill=(0, 0, 0))

# ---------- mascote com pose ----------
def mascot_pose(im, expr, x, y, size, T, rot=0.0, stretch=0.0, shake=0.0, alpha=1.0, breathe=True, blink=None):
    """stretch>0 alonga na vertical (queda rápida), <0 achata (impacto); shake = tremor em px.
    Pisca sozinho a cada ~3 s (blink=None) e "respira" (leve sobe e desce de escala)."""
    if blink is None: blink = ((T + x * 0.0013) % 3.1) < 0.12 and expr not in ("feliz", "rindo")
    if size >= 1000: mark("impact" if expr in ("choque", "nervoso") else "close", T)   # close no rosto
    if shake > 0: mark("tremble", T)
    spr = mascot(expr, size, blink)
    if breathe and abs(stretch) < 0.01: stretch = 0.025 * math.sin(T * 3.2 + x * 0.01)
    sx, sy = 1 - 0.35 * stretch, 1 + 0.45 * stretch
    if abs(stretch) > 0.01:
        spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
    if abs(rot) > 0.5: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    dx = shake * math.sin(T * 53); dy = shake * math.cos(T * 47)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda v: int(v * 0.35 * alpha)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (int(x - spr.width / 2 + 18 + dx), int(y - spr.height / 2 + 26 + dy)))
    paste_c(im, spr, x + dx, y + dy, alpha)

def drops(im, T, x, y, n=5, seed=2, col=(140, 210, 255)):
    """gotas de suor voando para cima (queda) a partir do mascote."""
    d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for j in range(n):
        ph = (T * rnd.uniform(1.2, 2.0) + rnd.random()) % 1
        px = x + rnd.uniform(-140, 140) + ph * rnd.uniform(-60, 60); py = y - 40 - ph * rnd.uniform(220, 420)
        r = 10 * (1 - ph) + 4
        d.ellipse([px - r, py - r * 1.4, px + r, py + r], fill=col + (int(255 * (1 - ph)),))
