import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_CACHE = {}
def font(sz, path=FB):
    k = (sz, path)
    if k not in FONT_CACHE:
        FONT_CACHE[k] = ImageFont.truetype(path, sz)
    return FONT_CACHE[k]

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t

# ---------- background ----------
def make_bg(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top, float)[None, None, :]; b = np.array(bot, float)[None, None, :]
    g = a * (1 - y) + b * y
    return np.repeat(g, W, axis=1).astype(np.uint8)

random.seed(7)
STARS = [(random.uniform(0, W), random.uniform(0, H * 0.75), random.uniform(1, 3.2), random.uniform(0, 6.28)) for _ in range(260)]
def draw_stars(d, t, alpha=1.0, ymax=H):
    for x, y, r, ph in STARS:
        if y > ymax: continue
        tw = 0.6 + 0.4 * math.sin(t * 2.2 + ph)
        v = int(255 * tw * alpha)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 15)))

# ---------- celestial bodies (pre-rendered sprites) ----------
def sphere(r, base, light=(-0.5, -0.6), shade=0.85, seed=0, kind="moon"):
    s = 2 * r + 4
    yy, xx = np.mgrid[0:s, 0:s].astype(float)
    cx = cy = s / 2
    nx = (xx - cx) / r; ny = (yy - cy) / r
    rr = nx ** 2 + ny ** 2
    mask = rr <= 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lx, ly = light; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
    dif = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    lum = 0.18 + shade * dif
    col = np.zeros((s, s, 3))
    rng = np.random.default_rng(seed)
    base = np.array(base, float)
    if kind == "moon":
        tex = np.ones((s, s))
        for _ in range(40):
            px, py = rng.uniform(0, s, 2); pr = rng.uniform(r * 0.04, r * 0.22)
            dd = ((xx - px) ** 2 + (yy - py) ** 2) / pr ** 2
            tex -= 0.18 * np.exp(-dd * 1.5)
        col = base[None, None, :] * tex[..., None]
    elif kind == "earth":
        col[:] = (30, 90, 200)
        land = np.zeros((s, s))
        for _ in range(14):
            px, py = rng.uniform(r * 0.2, s - r * 0.2, 2); pr = rng.uniform(r * 0.15, r * 0.45)
            land += np.exp(-(((xx - px) / pr) ** 2 + ((yy - py) / (pr * 0.7)) ** 2))
        lm = land > 0.6
        col[lm] = (60, 160, 80)
        ice = np.abs(ny) > 0.85
        col[ice] = (235, 240, 250)
    else:
        col[:] = base
        lum = 0.85 + 0.15 * nz + 0.1 * dif
    col = col * lum[..., None]
    img = np.zeros((s, s, 4), np.uint8)
    img[..., :3] = np.clip(col, 0, 255)
    edge = np.clip((1 - np.sqrt(rr)) * r / 1.5, 0, 1)
    img[..., 3] = (edge * 255 * mask).astype(np.uint8)
    return Image.fromarray(img, "RGBA")

def glow(r, color, strength=0.6):
    s = int(r * 4)
    yy, xx = np.mgrid[0:s, 0:s].astype(float)
    d = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / r
    a = np.clip(np.exp(-(d - 0.9) * 1.6), 0, 1) * strength * np.clip((2.0 - d) / 0.7, 0, 1)
    img = np.zeros((s, s, 4), np.uint8)
    img[..., :3] = color; img[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")

def paste_c(im, spr, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if alpha < 0.999:
        spr = spr.copy(); a = spr.getchannel("A").point(lambda v: int(v * alpha)); spr.putalpha(a)
    im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

# ---------- UI ----------
DOT = {"w": (235, 235, 235), "r": (240, 70, 70), "g": (70, 210, 110)}
def pill(im, text, cx, cy, kind="w", t=1.0, sz=46):
    if t <= 0: return
    f = font(sz)
    d0 = ImageDraw.Draw(im)
    tw = d0.textlength(text, font=f)
    pw = int(tw + sz * 2.4); ph = int(sz * 1.75)
    lay = Image.new("RGBA", (pw + 20, ph + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 10, 10 + pw, 10 + ph], radius=ph // 2, fill=(15, 15, 25, 215), outline=(255, 255, 255, 70), width=3)
    dr = sz * 0.36; dx = 10 + sz * 0.95; dy = 10 + ph / 2
    d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=DOT[kind])
    d.text((10 + sz * 1.65, 10 + ph / 2), text, font=f, fill=(255, 255, 255), anchor="lm")
    e = ease(t)
    sc = 0.7 + 0.3 * e
    paste_c(im, lay, cx, cy + (1 - e) * 30, alpha=e, scale=sc)

def title(im, text, t=1.0):
    d = ImageDraw.Draw(im)
    f = font(54)
    d.text((W / 2, 170), text, font=f, fill=(255, 255, 255, int(255 * t)), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))

HL = (255, 210, 40)
def caption(im, words, idx):
    """words: list of (text, highlight). show chunk containing idx, current word scaled."""
    if idx < 0: return
    n = 3
    start = (idx // n) * n
    chunk = words[start:start + n]
    f = font(84); fbig = font(92)
    d = ImageDraw.Draw(im)
    sp = d.textlength(" ", font=f)
    widths = [d.textlength(w.upper(), font=fbig if start + i == idx else f) for i, (w, _) in enumerate(chunk)]
    lines = [[]]; cur = 0
    for i, wd in enumerate(widths):
        if lines[-1] and cur + sp + wd > W - 140:
            lines.append([]); cur = 0
        cur += (sp if lines[-1] else 0) + wd; lines[-1].append(i)
    y0 = 1490 - (len(lines) - 1) * 55
    for li, line in enumerate(lines):
        lw = sum(widths[i] for i in line) + sp * (len(line) - 1)
        x = W / 2 - lw / 2; y = y0 + li * 110
        for i in line:
            w, hl = chunk[i]
            cur = start + i == idx
            col = HL if hl else (255, 255, 255)
            if cur and not hl: col = (255, 255, 255)
            ff = fbig if cur else f
            d.text((x, y), w.upper(), font=ff, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            x += widths[i] + sp
