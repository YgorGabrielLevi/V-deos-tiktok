# scenery.py — cenários e objetos prontos (no estilo da demo aprovada em 29/11).
# Tudo é gerado uma vez e cacheado; use nas funções de plano (shots) do make_film.
#   nebula()                 espaço com nebulosa roxa/rosa e estrelas (1080x1920)
#   earth(r)                 Terra com continentes, nuvens, luz e borda de atmosfera
#   atmosphere(r)            brilho azul em volta da Terra
#   dusk()                   pôr do sol synthwave: sol listrado, 3 camadas de montanhas, chão nevado
#   strata()                 corte do solo em camadas (crosta -> manto -> núcleo), de cima para baixo
#   tower(d, x, y, s, T)     torre/sonda com luzes piscando
#   digital_clock(im, T, t0, minutos, ...)   relógio neon inclinado contando até mm:00
#   big_panel(im, T, t0, linhas, ...)        painel tipo tela/HUD (ex.: "GPU 99%") com brilho
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib2 import W, H, font, clamp, ease, ease_out, ease_out_back, paste_c, radial, make_bg, HL
from lib import glow
from fx import fbm, colormap, mark

_C = {}
def _cache(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

def nebula(seed=31, tint=None):
    def mk():
        n = fbm(H // 2, W // 2, 5, seed, base=4); n2 = fbm(H // 2, W // 2, 4, seed + 1, base=7)
        stops = tint or [(0, (6, 4, 22)), (0.45, (20, 10, 55)), (0.62, (70, 20, 110)), (0.78, (150, 40, 140)), (1, (255, 120, 170))]
        col = colormap(n * 0.8 + n2 * 0.2, stops)
        col = col * (0.55 + 0.45 * (1 - np.linspace(0, 1, H // 2)[:, None, None]))
        im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
        d = ImageDraw.Draw(im); rnd = random.Random(seed)
        for _ in range(420):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1, 1, 2, 2, 3])
            v = rnd.randint(170, 255); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, 255))
        return im
    return _cache(("neb", seed, str(tint)), mk)

def earth(r=430, seed=12):
    def mk():
        s = 2 * r; yy, xx = np.mgrid[0:s, 0:s].astype(float)
        nx, ny = (xx - r) / r, (yy - r) / r; d2 = nx ** 2 + ny ** 2; m = d2 <= 1
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        land = fbm(s, s, 5, seed, base=4); clouds = fbm(s, s, 5, seed + 1, base=6)
        ocean = colormap(land, [(0, (10, 40, 120)), (0.5, (25, 90, 190)), (1, (60, 150, 230))])
        ground = colormap(land, [(0, (40, 110, 50)), (0.6, (70, 150, 60)), (0.8, (150, 140, 80)), (1, (230, 230, 230))])
        col = np.where((land > 0.53)[..., None], ground, ocean)
        cl = np.clip((clouds - 0.55) * 4, 0, 1)[..., None]
        col = col * (1 - cl * 0.85) + 245 * cl * 0.85
        light = np.clip(-0.55 * nx - 0.45 * ny + 0.7 * nz, 0, 1)
        col = col * (0.18 + 0.95 * light[..., None])
        rim = np.clip((np.sqrt(d2) - 0.86) / 0.14, 0, 1)[..., None] * m[..., None]
        col = col * (1 - rim * 0.5) + np.array([120, 180, 255]) * rim * 0.6
        img = np.zeros((s, s, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255)
        img[..., 3] = (np.clip((1 - np.sqrt(d2)) * r / 1.5, 0, 1) * 255).astype(np.uint8)
        return Image.fromarray(img, "RGBA")
    return _cache(("earth", r, seed), mk)

def atmosphere(r=430, col=(90, 160, 255)):
    return _cache(("atm", r, col), lambda: glow(r, col, 0.55))

def dusk(top=(40, 10, 70), bot=(255, 120, 90), snow=True):
    def mk():
        im = Image.fromarray(make_bg(top, bot)).convert("RGBA"); d = ImageDraw.Draw(im)
        sx, sy, sr = 540, 900, 260
        sun = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sun)
        for k in range(sr):
            t = k / sr; c = (255, int(220 - 120 * t), int(90 + 60 * t))
            hw = math.sqrt(sr * sr - (sr - k) ** 2)
            ds.line([sx - hw, sy - sr + k, sx + hw, sy - sr + k], fill=c + (255,))
        for j in range(6): ds.rectangle([0, sy - 60 + j * 34, W, sy - 60 + j * 34 + 8 + j * 2], fill=(0, 0, 0, 0))
        im.alpha_composite(radial(520, (255, 140, 120), 0.55, 1.4), (sx - 520, sy - 520)); im.alpha_composite(sun)
        for k, (col, base, amp, seed) in enumerate([((90, 40, 110), 980, 170, 1), ((60, 25, 85), 1060, 120, 2), ((35, 16, 60), 1130, 70, 3)]):
            rnd = random.Random(seed); pts = [(0, H)]
            for x in range(0, W + 41, 40): pts.append((x, base - amp * abs(math.sin(x / (180 + 60 * k) + seed)) - rnd.uniform(0, 25)))
            pts.append((W, H)); d.polygon(pts, fill=col)
        if snow:
            d.rectangle([0, 1180, W, H], fill=(225, 220, 245))
            for y in range(1180, H, 18): d.line([0, y, W, y], fill=(205, 200, 235), width=2)
        return im
    return _cache(("dusk", top, bot, snow), mk)

def strata():
    def mk():
        n = fbm(H, W // 2, 4, 9, base=6)
        band = np.linspace(0, 1, H)[:, None] + 0.06 * (n - 0.5)
        col = colormap(band, [(0, (110, 80, 50)), (0.22, (150, 100, 60)), (0.23, (95, 60, 40)), (0.45, (120, 70, 45)), (0.46, (170, 70, 35)),
                              (0.7, (200, 80, 30)), (0.71, (230, 120, 40)), (1, (255, 190, 80))])
        col *= (0.82 + 0.3 * n)[..., None]
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((W, H)).convert("RGBA")
    return _cache("strata", mk)

def tower(d, x, y, s, T, col=(30, 20, 40)):
    d.polygon([(x - 90 * s, y), (x + 90 * s, y), (x + 25 * s, y - 520 * s), (x - 25 * s, y - 520 * s)], outline=col, width=int(10 * s))
    for k in range(8):
        yy = y - k * 62 * s; hw = 90 * s - k * 8 * s
        d.line([x - hw, yy, x + hw - 8 * s, yy - 62 * s], fill=col, width=int(7 * s)); d.line([x + hw, yy, x - hw + 8 * s, yy - 62 * s], fill=col, width=int(7 * s))
    for k, yy in enumerate([y - 520 * s, y - 300 * s]):
        on = math.sin(T * 5 + k) > 0
        d.ellipse([x - 14 * s, yy - 14 * s, x + 14 * s, yy + 14 * s], fill=(255, 70, 70) if on else (90, 30, 30))

def _panel(txt_lines, col, w=900, h=420, sz=196):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 30, w - 20, h - 20], 40, fill=(18, 18, 26), outline=(70, 70, 90), width=8)
    d.rounded_rectangle([50, 60, w - 50, h - 50], 26, fill=(6, 10, 10))
    g = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    n = len(txt_lines)
    for k, t in enumerate(txt_lines):
        f = font(sz if n == 1 else int(sz * 0.42))
        dg.text((w / 2, h / 2 + 5 if n == 1 else 60 + (h - 110) * (k + 0.5) / n), t, font=f, fill=col + (255,), anchor="mm")
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(16))); lay.alpha_composite(g)
    refl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(refl).polygon([(60, 60), (w * 0.47, 60), (w * 0.29, h - 50), (60, h - 50)], fill=(255, 255, 255, 18))
    lay.alpha_composite(refl)
    return lay

def digital_clock(im, T, t0, minutes, x=540, y=880, col=(70, 255, 140), countdown=False, dur=1.6):
    """countdown=False: conta 00:00 -> mm:00; True: desce de mm:00 até 00:00 (fica vermelho no fim).
    dur = duração da contagem em segundos (ex.: 10/60 min com dur=3 para uma contagem de 10 s)."""
    k = clamp((T - t0) / dur); v = minutes * ease_out(k)
    if 0 < k < 1: mark("clock", T)
    if countdown: v = minutes * (1 - k)
    if countdown and v < minutes * 0.2: col = (255, 70, 60)
    mm = int(v); ss = int((v - mm) * 60)
    lay = _panel([f"{mm:02d}:{ss:02d}"], col)
    e = ease_out_back(clamp((T - t0 + 0.25) / 0.45))
    paste_c(im, radial(520, col, 0.25, 1.5), x, y, 1)
    rot = lay.rotate(-4 + 1.5 * math.sin(T * 1.5), resample=Image.BICUBIC, expand=True)
    paste_c(im, rot, x, y + 20 * math.sin(T * 2), clamp((T - t0 + 0.25) * 4), max(0.05, e) * 1.08)

def big_panel(im, T, t0, lines, x=540, y=760, col=(70, 255, 140)):
    lay = _panel(lines, col, 900, 120 + 110 * len(lines))
    e = ease_out_back(clamp((T - t0) / 0.45))
    paste_c(im, radial(480, col, 0.2, 1.5), x, y, 1)
    rot = lay.rotate(3 * math.sin(T * 1.2), resample=Image.BICUBIC, expand=True)
    paste_c(im, rot, x, y, clamp((T - t0) * 4), max(0.05, e))
