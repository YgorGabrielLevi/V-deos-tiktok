# mascot.py — o mascote fixo da série "E Se...? Ciência".
# Bolinha amarela com antena em "?", olhos grandes e mãozinhas. Expressões:
#   "choque"  (abertura e capa: olhos arregalados, boca em O, mãos no rosto)
#   "curioso" (sobrancelha levantada, mão no queixo)
#   "feliz"   (olhos fechados sorrindo, braços para cima — final / boa notícia)
# mascot(expr, size) devolve um sprite RGBA (cacheado). Desenho feito em 2x e reduzido.
import math
from PIL import Image, ImageDraw, ImageFilter

YEL = (255, 210, 40); YEL_D = (232, 170, 20); INK = (24, 16, 34); WHITE = (255, 255, 255)
BLUSH = (255, 140, 120, 150)
_CACHE = {}

def _draw(expr, S):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, R = S * 0.5, S * 0.6, S * 0.3
    lw = max(4, int(S * 0.016))
    # sombra no chão
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([cx - R * 0.8, cy + R * 1.02, cx + R * 0.8, cy + R * 1.18], fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.012))); d = ImageDraw.Draw(im)
    # antena em "?"
    ax, ay = cx + R * 0.05, cy - R * 0.98
    d.arc([ax - R * 0.28, ay - R * 0.62, ax + R * 0.28, ay - R * 0.06], 180, 90, fill=INK, width=int(lw * 1.6))
    d.line([ax + R * 0.0, ay - R * 0.06, ax, ay + R * 0.06], fill=INK, width=int(lw * 1.6))
    # braços atrás do corpo (feliz: para cima)
    if expr == "feliz":
        for sgn in (-1, 1):
            d.line([cx + sgn * R * 0.85, cy - R * 0.1, cx + sgn * R * 1.25, cy - R * 0.75], fill=INK, width=int(lw * 2.6))
            d.line([cx + sgn * R * 0.85, cy - R * 0.1, cx + sgn * R * 1.25, cy - R * 0.75], fill=YEL_D, width=int(lw * 1.2))
            d.ellipse([cx + sgn * R * 1.25 - R * 0.13, cy - R * 0.88, cx + sgn * R * 1.25 + R * 0.13, cy - R * 0.62], fill=YEL, outline=INK, width=lw)
    # corpo com luz e sombra
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=YEL_D, outline=INK, width=lw)
    d.ellipse([cx - R * 0.94, cy - R * 0.98, cx + R * 0.86, cy + R * 0.8], fill=YEL)
    d.ellipse([cx - R * 0.62, cy - R * 0.78, cx - R * 0.2, cy - R * 0.5], fill=(255, 240, 170))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK, width=lw)
    # bochechas
    bl = Image.new("RGBA", (S, S), (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
    for sgn in (-1, 1): db.ellipse([cx + sgn * R * 0.58 - R * 0.17, cy + R * 0.12, cx + sgn * R * 0.58 + R * 0.17, cy + R * 0.3], fill=BLUSH)
    im.alpha_composite(bl); d = ImageDraw.Draw(im)
    ey = cy - R * 0.18; ex = R * 0.36
    if expr == "feliz":
        for sgn in (-1, 1):
            d.arc([cx + sgn * ex - R * 0.17, ey - R * 0.12, cx + sgn * ex + R * 0.17, ey + R * 0.2], 200, 340, fill=INK, width=int(lw * 1.5))
        d.chord([cx - R * 0.36, cy + R * 0.05, cx + R * 0.36, cy + R * 0.62], 0, 180, fill=INK)
        d.chord([cx - R * 0.2, cy + R * 0.33, cx + R * 0.2, cy + R * 0.6], 0, 180, fill=(240, 90, 100))
    else:
        er = R * (0.24 if expr == "choque" else 0.2)
        for sgn in (-1, 1):
            d.ellipse([cx + sgn * ex - er, ey - er * 1.1, cx + sgn * ex + er, ey + er * 1.1], fill=WHITE, outline=INK, width=lw)
            pr = er * (0.38 if expr == "choque" else 0.55)
            px = cx + sgn * ex + (er * 0.25 if expr == "curioso" else 0)
            d.ellipse([px - pr, ey - pr, px + pr, ey + pr], fill=INK)
            d.ellipse([px - pr * 0.2 - pr * 0.35, ey - pr * 0.75, px - pr * 0.2 + pr * 0.05, ey - pr * 0.35], fill=WHITE)
        # sobrancelhas
        if expr == "choque":
            for sgn in (-1, 1):
                d.arc([cx + sgn * ex - R * 0.22, ey - R * 0.62, cx + sgn * ex + R * 0.22, ey - R * 0.3], 200, 340, fill=INK, width=int(lw * 1.4))
            d.ellipse([cx - R * 0.17, cy + R * 0.18, cx + R * 0.17, cy + R * 0.66], fill=INK)
            d.ellipse([cx - R * 0.1, cy + R * 0.42, cx + R * 0.1, cy + R * 0.62], fill=(240, 90, 100))
            # gota de suor
            gx, gy = cx + R * 0.82, cy - R * 0.55
            d.polygon([(gx, gy - R * 0.2), (gx - R * 0.09, gy), (gx + R * 0.09, gy)], fill=(120, 200, 255))
            d.ellipse([gx - R * 0.09, gy - R * 0.08, gx + R * 0.09, gy + R * 0.1], fill=(120, 200, 255))
        else:  # curioso
            d.line([cx - ex - R * 0.18, ey - R * 0.36, cx - ex + R * 0.18, ey - R * 0.4], fill=INK, width=int(lw * 1.4))
            d.arc([cx + ex - R * 0.2, ey - R * 0.66, cx + ex + R * 0.2, ey - R * 0.34], 200, 340, fill=INK, width=int(lw * 1.4))
            d.arc([cx - R * 0.2, cy + R * 0.18, cx + R * 0.26, cy + R * 0.48], 20, 160, fill=INK, width=int(lw * 1.4))
    # mãos
    if expr == "choque":
        for sgn in (-1, 1):
            hx, hy = cx + sgn * R * 0.9, cy + R * 0.25
            d.ellipse([hx - R * 0.17, hy - R * 0.2, hx + R * 0.17, hy + R * 0.2], fill=YEL, outline=INK, width=lw)
    elif expr == "curioso":
        hx, hy = cx + R * 0.15, cy + R * 0.82
        d.ellipse([hx - R * 0.17, hy - R * 0.15, hx + R * 0.17, hy + R * 0.17], fill=YEL, outline=INK, width=lw)
    # pezinhos
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.38
        d.ellipse([fx - R * 0.24, cy + R * 0.86, fx + R * 0.24, cy + R * 1.08], fill=YEL_D, outline=INK, width=lw)
    return im

def mascot(expr="choque", size=600):
    k = (expr, size)
    if k not in _CACHE:
        big = _draw(expr, size * 2)
        _CACHE[k] = big.resize((size, size), Image.LANCZOS)
    return _CACHE[k]
