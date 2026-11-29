# mascot.py — o mascote fixo da série "E Se...? Ciência".
# Bolinha amarela com antena em "?", olhos grandes e mãozinhas. Expressões:
#   "choque"  (abertura e capa: olhos arregalados, boca em O, mãos no rosto)
#   "curioso" (sobrancelha levantada, mão no queixo)
#   "feliz"   (olhos fechados sorrindo, braços para cima — final / boa notícia)
#   "rindo"   (gargalhada, olhos apertados)   "nervoso" (sorriso tremido, suando)
#   "determinado" (sobrancelhas franzidas, punhos fechados)
# mascot(expr, size) devolve um sprite RGBA (cacheado). Desenho feito em 2x e reduzido.
import math
from PIL import Image, ImageDraw, ImageFilter

YEL = (255, 210, 40); YEL_D = (232, 170, 20); INK = (24, 16, 34); WHITE = (255, 255, 255)
BLUSH = (255, 140, 120, 150)
_CACHE = {}

def _draw(expr, S, blink=False):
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
    if expr in ("feliz", "rindo"):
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
    W2 = int(lw * 1.5)
    def closed_eyes(up=True):
        for sgn in (-1, 1):
            if up: d.arc([cx + sgn * ex - R * 0.17, ey - R * 0.12, cx + sgn * ex + R * 0.17, ey + R * 0.2], 200, 340, fill=INK, width=W2)
            else: d.line([cx + sgn * ex - R * 0.15, ey, cx + sgn * ex + R * 0.15, ey], fill=INK, width=W2)
    def open_eyes(er, pr_k, look=0.0, squint=0.0):
        for sgn in (-1, 1):
            d.ellipse([cx + sgn * ex - er, ey - er * 1.1 * (1 - squint), cx + sgn * ex + er, ey + er * 1.1], fill=WHITE, outline=INK, width=lw)
            pr = er * pr_k; px = cx + sgn * ex + er * look; py = ey + er * 0.25 * squint
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
            d.ellipse([px - pr * 0.55, py - pr * 0.75, px - pr * 0.15, py - pr * 0.35], fill=WHITE)
            if squint: d.rectangle([cx + sgn * ex - er - lw, ey - er * 1.2, cx + sgn * ex + er + lw, ey - er * 1.1 * (1 - squint) + lw], fill=YEL)
    def sweat(x, y, k=1.0):
        d.polygon([(x, y - R * 0.2 * k), (x - R * 0.09 * k, y), (x + R * 0.09 * k, y)], fill=(120, 200, 255))
        d.ellipse([x - R * 0.09 * k, y - R * 0.08 * k, x + R * 0.09 * k, y + R * 0.1 * k], fill=(120, 200, 255))
    if expr == "feliz":
        closed_eyes()
        d.chord([cx - R * 0.36, cy + R * 0.05, cx + R * 0.36, cy + R * 0.62], 0, 180, fill=INK)
        d.chord([cx - R * 0.2, cy + R * 0.33, cx + R * 0.2, cy + R * 0.6], 0, 180, fill=(240, 90, 100))
    elif expr == "rindo":
        for sgn in (-1, 1):  # olhos ">" "<" apertados de tanto rir
            x0 = cx + sgn * ex
            d.line([x0 + sgn * R * 0.14, ey - R * 0.12, x0 - sgn * R * 0.1, ey, x0 + sgn * R * 0.14, ey + R * 0.12], fill=INK, width=W2, joint="curve")
        d.chord([cx - R * 0.45, cy - R * 0.02, cx + R * 0.45, cy + R * 0.8], 0, 180, fill=INK)
        d.chord([cx - R * 0.26, cy + R * 0.4, cx + R * 0.26, cy + R * 0.78], 0, 180, fill=(240, 90, 100))
        d.rectangle([cx - R * 0.3, cy + R * 0.37, cx + R * 0.3, cy + R * 0.44], fill=WHITE)
        for sgn in (-1, 1): sweat(cx + sgn * R * 0.62, cy - R * 0.02, 0.8)  # lágrimas de riso
    elif blink:
        closed_eyes(up=False)
    if expr in ("feliz", "rindo"):
        pass
    elif expr == "choque":
        if not blink: open_eyes(R * 0.24, 0.38)
        for sgn in (-1, 1):
            d.arc([cx + sgn * ex - R * 0.22, ey - R * 0.62, cx + sgn * ex + R * 0.22, ey - R * 0.3], 200, 340, fill=INK, width=int(lw * 1.4))
        d.ellipse([cx - R * 0.17, cy + R * 0.18, cx + R * 0.17, cy + R * 0.66], fill=INK)
        d.ellipse([cx - R * 0.1, cy + R * 0.42, cx + R * 0.1, cy + R * 0.62], fill=(240, 90, 100))
        sweat(cx + R * 0.82, cy - R * 0.55)
    elif expr == "curioso":
        if not blink: open_eyes(R * 0.2, 0.55, look=0.25)
        d.line([cx - ex - R * 0.18, ey - R * 0.36, cx - ex + R * 0.18, ey - R * 0.4], fill=INK, width=int(lw * 1.4))
        d.arc([cx + ex - R * 0.2, ey - R * 0.66, cx + ex + R * 0.2, ey - R * 0.34], 200, 340, fill=INK, width=int(lw * 1.4))
        d.arc([cx - R * 0.2, cy + R * 0.18, cx + R * 0.26, cy + R * 0.48], 20, 160, fill=INK, width=int(lw * 1.4))
    elif expr == "nervoso":
        if not blink: open_eyes(R * 0.2, 0.42, look=-0.3)
        for sgn in (-1, 1):  # sobrancelhas preocupadas (subindo para o centro)
            d.line([cx + sgn * (ex + R * 0.2), ey - R * 0.34, cx + sgn * (ex - R * 0.16), ey - R * 0.46], fill=INK, width=int(lw * 1.4))
        pts = [(cx - R * 0.32 + k * R * 0.08, cy + R * 0.36 + (R * 0.05 if k % 2 else -R * 0.05)) for k in range(9)]
        d.line(pts, fill=INK, width=int(lw * 1.3), joint="curve")   # sorriso tremido
        sweat(cx + R * 0.8, cy - R * 0.5); sweat(cx - R * 0.78, cy - R * 0.62, 0.75); sweat(cx + R * 0.62, cy - R * 0.82, 0.6)
    elif expr == "determinado":
        if not blink: open_eyes(R * 0.2, 0.55, squint=0.35)
        for sgn in (-1, 1):  # sobrancelhas franzidas (descendo para o centro)
            d.line([cx + sgn * (ex + R * 0.22), ey - R * 0.44, cx + sgn * (ex - R * 0.18), ey - R * 0.3], fill=INK, width=int(lw * 1.8))
        d.arc([cx - R * 0.05, cy + R * 0.2, cx + R * 0.32, cy + R * 0.46], 10, 150, fill=INK, width=int(lw * 1.4))  # meio sorriso
    # mãos
    if expr in ("choque", "nervoso"):
        for sgn in (-1, 1):
            hx, hy = cx + sgn * R * 0.9, cy + R * (0.25 if expr == "choque" else 0.55)
            d.ellipse([hx - R * 0.17, hy - R * 0.2, hx + R * 0.17, hy + R * 0.2], fill=YEL, outline=INK, width=lw)
    elif expr == "determinado":
        for sgn in (-1, 1):  # punhos fechados
            hx, hy = cx + sgn * R * 1.0, cy + R * 0.45
            d.rounded_rectangle([hx - R * 0.17, hy - R * 0.17, hx + R * 0.17, hy + R * 0.17], int(R * 0.07), fill=YEL, outline=INK, width=lw)
    elif expr == "curioso":
        hx, hy = cx + R * 0.15, cy + R * 0.82
        d.ellipse([hx - R * 0.17, hy - R * 0.15, hx + R * 0.17, hy + R * 0.17], fill=YEL, outline=INK, width=lw)
    # pezinhos
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.38
        d.ellipse([fx - R * 0.24, cy + R * 0.86, fx + R * 0.24, cy + R * 1.08], fill=YEL_D, outline=INK, width=lw)
    return im

EXPRS = ("choque", "curioso", "feliz", "rindo", "nervoso", "determinado")
def mascot(expr="choque", size=600, blink=False):
    """expr: choque | curioso | feliz | rindo | nervoso | determinado; blink fecha os olhos (piscar)."""
    k = (expr, size, blink)
    if k not in _CACHE:
        big = _draw(expr, size * 2, blink)
        _CACHE[k] = big.resize((size, size), Image.LANCZOS)
    return _CACHE[k]
