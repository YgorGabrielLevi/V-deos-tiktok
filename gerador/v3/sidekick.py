# sidekick.py — 2º personagem da série: BIT, o robô explicador (escolhido em 30/11). Opções desenhadas (o "explicador") no mesmo traço do mascote:
# contorno escuro grosso, corpo redondo com luz/sombra, bochechas, olhos grandes.
#   atomo(size)  — "Prof. Átomo": bolinha roxa de óculos, jaleco e antena de átomo
#   robo(size)   — "Bit": robozinho ciano com rosto em tela e antena com luz
#   coruja(size) — "Dra. Coruja": coruja de óculos e capelo
# Cada um aparece "explicando" (dedo levantado). Feito em 2x e reduzido.
import math
from PIL import Image, ImageDraw, ImageFilter

INK = (24, 16, 34); WHITE = (255, 255, 255); BLUSH = (255, 140, 120, 150)

def _base(S):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([S * 0.26, S * 0.9, S * 0.74, S * 0.98], fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.012)))
    return im

def _eyes(d, cx, ey, ex, er, lw, look=0.15):
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * ex - er, ey - er * 1.1, cx + sgn * ex + er, ey + er * 1.1], fill=WHITE, outline=INK, width=lw)
        pr = er * 0.5; px = cx + sgn * ex + er * look; py = ey
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
        d.ellipse([px - pr * 0.55, py - pr * 0.75, px - pr * 0.15, py - pr * 0.35], fill=WHITE)

def _blush(im, cx, y, dx, r):
    bl = Image.new("RGBA", im.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
    for sgn in (-1, 1): db.ellipse([cx + sgn * dx - r, y - r * 0.55, cx + sgn * dx + r, y + r * 0.55], fill=BLUSH)
    im.alpha_composite(bl)

def _finger(d, x, y, R, col, lw):
    """mão com o indicador levantado (gesto de explicar)."""
    d.line([x, y + R * 0.35, x + R * 0.18, y - R * 0.05], fill=INK, width=int(lw * 2.6))
    d.line([x, y + R * 0.35, x + R * 0.18, y - R * 0.05], fill=col, width=int(lw * 1.2))
    d.ellipse([x + R * 0.05, y - R * 0.18, x + R * 0.33, y + R * 0.08], fill=col, outline=INK, width=lw)
    d.rounded_rectangle([x + R * 0.14, y - R * 0.42, x + R * 0.25, y - R * 0.1], int(R * 0.05), fill=col, outline=INK, width=lw)

def _smile(d, cx, y, R, lw):
    d.chord([cx - R * 0.22, y - R * 0.1, cx + R * 0.22, y + R * 0.22], 0, 180, fill=INK)
    d.chord([cx - R * 0.12, y + R * 0.06, cx + R * 0.12, y + R * 0.21], 0, 180, fill=(240, 90, 100))

def _draw_atomo(S):
    im = _base(S); d = ImageDraw.Draw(im)
    cx, cy, R = S * 0.5, S * 0.58, S * 0.3; lw = max(4, int(S * 0.016))
    PUR, PUR_D = (150, 110, 255), (110, 75, 215)
    # antena de átomo
    ax, ay = cx, cy - R * 1.28
    d.line([cx, cy - R * 0.95, ax, ay + R * 0.12], fill=INK, width=int(lw * 1.4))
    for a in (0, 60, 120):
        orb = Image.new("RGBA", im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(orb)
        do.ellipse([ax - R * 0.34, ay - R * 0.12, ax + R * 0.34, ay + R * 0.12], outline=INK, width=int(lw * 1.1))
        im.alpha_composite(orb.rotate(a, center=(ax, ay), resample=Image.BICUBIC))
    d = ImageDraw.Draw(im); d.ellipse([ax - R * 0.08, ay - R * 0.08, ax + R * 0.08, ay + R * 0.08], fill=(255, 210, 40), outline=INK, width=lw)
    # jaleco (gola branca) atrás do corpo, embaixo
    d.chord([cx - R * 0.95, cy - R * 0.2, cx + R * 0.95, cy + R * 1.05], 20, 160, fill=WHITE, outline=INK, width=lw)
    # corpo
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=PUR_D, outline=INK, width=lw)
    d.ellipse([cx - R * 0.94, cy - R * 0.98, cx + R * 0.86, cy + R * 0.8], fill=PUR)
    d.ellipse([cx - R * 0.62, cy - R * 0.78, cx - R * 0.2, cy - R * 0.5], fill=(200, 180, 255))
    d.polygon([(cx - R * 0.55, cy + R * 0.83), (cx, cy + R * 0.45), (cx + R * 0.55, cy + R * 0.83), (cx + R * 0.3, cy + R * 0.97), (cx - R * 0.3, cy + R * 0.97)], fill=WHITE)
    d.line([cx - R * 0.55, cy + R * 0.83, cx, cy + R * 0.45, cx + R * 0.55, cy + R * 0.83], fill=INK, width=lw)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK, width=lw)
    _blush(im, cx, cy + R * 0.2, R * 0.6, R * 0.17); d = ImageDraw.Draw(im)
    ey, ex, er = cy - R * 0.15, R * 0.36, R * 0.2
    _eyes(d, cx, ey, ex, er, lw)
    for sgn in (-1, 1):   # óculos redondos
        d.ellipse([cx + sgn * ex - er * 1.45, ey - er * 1.45, cx + sgn * ex + er * 1.45, ey + er * 1.45], outline=INK, width=int(lw * 1.2))
    d.line([cx - ex + er * 1.45, ey, cx + ex - er * 1.45, ey], fill=INK, width=int(lw * 1.2))
    _smile(d, cx, cy + R * 0.32, R, lw)
    _finger(d, cx + R * 0.9, cy - R * 0.05, R, PUR, lw)
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.38
        d.ellipse([fx - R * 0.24, cy + R * 0.88, fx + R * 0.24, cy + R * 1.08], fill=PUR_D, outline=INK, width=lw)
    return im

def _draw_robo(S, expr="explicando", blink=False):
    """Bit, o robô explicador. expr: explicando | feliz | alerta | pensando."""
    im = _base(S); d = ImageDraw.Draw(im)
    cx, cy, R = S * 0.5, S * 0.58, S * 0.3; lw = max(4, int(S * 0.016))
    CY, CY_D = (90, 220, 230), (50, 170, 190)
    lamp = (255, 90, 90) if expr != "feliz" else (120, 255, 160)
    d.line([cx, cy - R * 0.95, cx, cy - R * 1.3], fill=INK, width=int(lw * 1.4))
    d.ellipse([cx - R * 0.12, cy - R * 1.45, cx + R * 0.12, cy - R * 1.2], fill=lamp, outline=INK, width=lw)
    if expr == "feliz":   # braços para cima
        for sgn in (-1, 1):
            d.line([cx + sgn * R * 0.9, cy, cx + sgn * R * 1.3, cy - R * 0.6], fill=INK, width=int(lw * 2.6))
            d.line([cx + sgn * R * 0.9, cy, cx + sgn * R * 1.3, cy - R * 0.6], fill=CY, width=int(lw * 1.2))
            d.ellipse([cx + sgn * R * 1.3 - R * 0.13, cy - R * 0.73, cx + sgn * R * 1.3 + R * 0.13, cy - R * 0.47], fill=CY, outline=INK, width=lw)
    for sgn in (-1, 1):  # orelhas/parafusos
        d.rounded_rectangle([cx + sgn * R * 1.0 - R * 0.12, cy - R * 0.35, cx + sgn * R * 1.0 + R * 0.12, cy + R * 0.15], int(R * 0.06), fill=CY_D, outline=INK, width=lw)
    d.rounded_rectangle([cx - R, cy - R * 0.95, cx + R, cy + R], int(R * 0.45), fill=CY_D, outline=INK, width=lw)
    d.rounded_rectangle([cx - R * 0.94, cy - R * 0.92, cx + R * 0.86, cy + R * 0.8], int(R * 0.4), fill=CY)
    d.rounded_rectangle([cx - R * 0.8, cy - R * 0.88, cx - R * 0.3, cy - R * 0.72], int(R * 0.08), fill=(170, 245, 250))
    d.rounded_rectangle([cx - R, cy - R * 0.95, cx + R, cy + R], int(R * 0.45), outline=INK, width=lw)
    # tela do rosto
    d.rounded_rectangle([cx - R * 0.72, cy - R * 0.62, cx + R * 0.72, cy + R * 0.42], int(R * 0.22), fill=(20, 30, 50), outline=INK, width=lw)
    g = (120, 255, 200); ey = cy - R * 0.2; W2 = int(lw * 1.4)
    if blink and expr in ("explicando", "pensando"):
        for sgn in (-1, 1): d.line([cx + sgn * R * 0.32 - R * 0.11, ey, cx + sgn * R * 0.32 + R * 0.11, ey], fill=g, width=W2)
    elif expr == "feliz":
        for sgn in (-1, 1): d.arc([cx + sgn * R * 0.32 - R * 0.13, ey - R * 0.1, cx + sgn * R * 0.32 + R * 0.13, ey + R * 0.16], 200, 340, fill=g, width=W2)
    elif expr == "alerta":
        g = (255, 210, 80)
        for sgn in (-1, 1): d.ellipse([cx + sgn * R * 0.32 - R * 0.14, ey - R * 0.17, cx + sgn * R * 0.32 + R * 0.14, ey + R * 0.17], fill=g)
    elif expr == "pensando":
        for sgn in (-1, 1): d.rounded_rectangle([cx + sgn * R * 0.32 - R * 0.11, ey - R * 0.06, cx + sgn * R * 0.32 + R * 0.11, ey + R * 0.1], int(R * 0.04), fill=g)
    else:
        for sgn in (-1, 1): d.rounded_rectangle([cx + sgn * R * 0.32 - R * 0.11, ey - R * 0.17, cx + sgn * R * 0.32 + R * 0.11, ey + R * 0.17], int(R * 0.06), fill=g)
    if expr == "alerta":
        d.ellipse([cx - R * 0.1, cy + R * 0.02, cx + R * 0.1, cy + R * 0.28], outline=g, width=W2)
    elif expr == "pensando":
        d.line([cx - R * 0.18, cy + R * 0.15, cx + R * 0.18, cy + R * 0.12], fill=g, width=W2)
        for k in range(3): d.ellipse([cx + R * (0.55 + k * 0.2), cy - R * (1.0 + k * 0.22), cx + R * (0.65 + k * 0.24), cy - R * (0.9 + k * 0.18)], fill=WHITE, outline=INK, width=max(2, lw // 2))
    else:
        d.arc([cx - R * 0.22, cy - R * 0.05, cx + R * 0.22, cy + R * 0.25], 20, 160, fill=g, width=W2)
    _blush(im, cx, cy + R * 0.58, R * 0.5, R * 0.14); d = ImageDraw.Draw(im)
    if expr == "explicando":
        _finger(d, cx + R * 0.95, cy + R * 0.05, R * 1.3, CY, lw)
    elif expr == "alerta":
        for sgn in (-1, 1): d.ellipse([cx + sgn * R * 1.05 - R * 0.15, cy + R * 0.2, cx + sgn * R * 1.05 + R * 0.15, cy + R * 0.5], fill=CY, outline=INK, width=lw)
    elif expr == "pensando":
        d.ellipse([cx + R * 0.35, cy + R * 0.55, cx + R * 0.65, cy + R * 0.85], fill=CY, outline=INK, width=lw)
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.4
        d.rounded_rectangle([fx - R * 0.22, cy + R * 0.92, fx + R * 0.22, cy + R * 1.1], int(R * 0.06), fill=CY_D, outline=INK, width=lw)
    return im

def _draw_coruja(S):
    im = _base(S); d = ImageDraw.Draw(im)
    cx, cy, R = S * 0.5, S * 0.6, S * 0.3; lw = max(4, int(S * 0.016))
    BR, BR_D, BELLY = (190, 130, 85), (150, 95, 60), (245, 220, 180)
    for sgn in (-1, 1):  # tufos/orelhas
        d.polygon([(cx + sgn * R * 0.45, cy - R * 0.8), (cx + sgn * R * 0.85, cy - R * 1.15), (cx + sgn * R * 0.82, cy - R * 0.55)], fill=BR_D, outline=INK)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=BR_D, outline=INK, width=lw)
    d.ellipse([cx - R * 0.94, cy - R * 0.98, cx + R * 0.86, cy + R * 0.8], fill=BR)
    d.ellipse([cx - R * 0.55, cy - R * 0.05, cx + R * 0.55, cy + R * 0.95], fill=BELLY)
    for k in range(3):
        for j in range(3 - (k % 2)):
            x = cx - R * 0.25 + j * R * 0.25 + (R * 0.12 if k % 2 else 0); y = cy + R * 0.3 + k * R * 0.18
            d.arc([x - R * 0.08, y - R * 0.05, x + R * 0.08, y + R * 0.08], 20, 160, fill=BR_D, width=max(2, lw // 2))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK, width=lw)
    ey, ex, er = cy - R * 0.35, R * 0.36, R * 0.22
    for sgn in (-1, 1): d.ellipse([cx + sgn * ex - er * 1.5, ey - er * 1.5, cx + sgn * ex + er * 1.5, ey + er * 1.5], fill=BELLY)
    _eyes(d, cx, ey, ex, er, lw)
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * ex - er * 1.5, ey - er * 1.5, cx + sgn * ex + er * 1.5, ey + er * 1.5], outline=INK, width=int(lw * 1.2))
    d.polygon([(cx - R * 0.1, cy - R * 0.12), (cx + R * 0.1, cy - R * 0.12), (cx, cy + R * 0.08)], fill=(255, 170, 40), outline=INK)
    # capelo
    d.polygon([(cx - R * 0.65, cy - R * 1.02), (cx, cy - R * 1.25), (cx + R * 0.65, cy - R * 1.02), (cx, cy - R * 0.8)], fill=(40, 30, 60), outline=INK)
    d.rectangle([cx - R * 0.3, cy - R * 0.98, cx + R * 0.3, cy - R * 0.78], fill=(40, 30, 60))
    d.line([cx + R * 0.05, cy - R * 1.02, cx + R * 0.6, cy - R * 0.75], fill=(255, 210, 40), width=lw)
    d.ellipse([cx + R * 0.53, cy - R * 0.8, cx + R * 0.68, cy - R * 0.62], fill=(255, 210, 40))
    _blush(im, cx, cy + R * 0.05, R * 0.62, R * 0.13); d = ImageDraw.Draw(im)
    _finger(d, cx + R * 0.9, cy - R * 0.05, R, BR, lw)
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.3
        d.ellipse([fx - R * 0.2, cy + R * 0.9, fx + R * 0.2, cy + R * 1.06], fill=(255, 170, 40), outline=INK, width=lw)
    return im

_C = {}
def _get(name, fn, size):
    if (name, size) not in _C: _C[(name, size)] = fn(size * 2).resize((size, size), Image.LANCZOS)
    return _C[(name, size)]
def atomo(size=600): return _get("atomo", _draw_atomo, size)
def robo(size=600): return bit("explicando", size)

BIT_EXPRS = ("explicando", "feliz", "alerta", "pensando")
def bit(expr="explicando", size=600, blink=False):
    """Bit, o 2º personagem fixo da série (escolhido em 30/11): explica os termos técnicos."""
    k = ("bit", expr, size, blink)
    if k not in _C: _C[k] = _draw_robo(size * 2, expr, blink).resize((size, size), Image.LANCZOS)
    return _C[k]
def coruja(size=600): return _get("coruja", _draw_coruja, size)
