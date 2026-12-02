# art.py — sprites mais caprichados (desde 01/12, pedido do Gabriel: "menos polígono, mais imagem")
# Tudo em numpy (texturas, luz, fogo com turbulência) ou desenhado em 3x e reduzido com LANCZOS (bordas suaves).
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fx import fbm, colormap

def ss(w, h, draw, k=3):
    """desenha em k vezes o tamanho (draw(d, lay, k)) e reduz: bordas lisas, sem cara de polígono."""
    lay = Image.new("RGBA", (int(w * k), int(h * k)), (0, 0, 0, 0)); draw(ImageDraw.Draw(lay), lay, k)
    return lay.resize((int(w), int(h)), Image.LANCZOS)

def curve(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]

def tube(d, pts, r0, r1, fill):
    """traço que afina (pescoço, cauda, tronco, folha) feito de círculos ao longo da curva."""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / max(1, n - 1); d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

def shade_mask(mask, top, bot, seed=1, tex=0.25, rim=None):
    """pinta uma máscara (L) com degradê vertical + textura de ruído (+ luz de borda opcional)."""
    w, h = mask.size; m = np.asarray(mask).astype(np.float32) / 255
    t = np.linspace(0, 1, h)[:, None]
    col = np.array(top, np.float32) * (1 - t[..., None]) + np.array(bot, np.float32) * t[..., None]
    col = np.broadcast_to(col, (h, w, 3)).copy()
    n = np.asarray(Image.fromarray((fbm(max(8, h // 3), max(8, w // 3), 4, seed, base=6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    col *= (1 - tex / 2 + tex * n)[..., None]
    if rim is not None:
        er = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(2, w // 120)))).astype(np.float32) / 255
        edge = np.clip((m - er) * 3, 0, 1)
        col = col * (1 - edge[..., None]) + np.array(rim, np.float32) * edge[..., None]
    img = np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8)
    return Image.fromarray(img, "RGBA")

# ---------- rocha com crateras e relevo ----------
_RK = {}
def rock_hd(r, seed=4, hot=True, cold=False):
    key = (r, seed, hot, cold)
    if key in _RK: return _RK[key]
    s = 4 * r; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    nx, ny = (xx - s / 2) / (2 * r), (yy - s / 2) / (2 * r)
    n = fbm(s, s, 6, seed, base=4); n2 = fbm(s, s, 3, seed + 7, base=10)
    rr = np.sqrt((nx * (1.12 if cold else 1)) ** 2 + ny ** 2) * (1 + 0.16 * (n2 - 0.5))
    h = 0.5 * n
    rnd = random.Random(seed)
    for _ in range(7):                                    # crateras suaves: buraco + borda levantada
        cx, cy, cr = rnd.uniform(-0.55, 0.55), rnd.uniform(-0.55, 0.55), rnd.uniform(0.08, 0.22)
        dd = np.sqrt((nx - cx) ** 2 + (ny - cy) ** 2) / cr
        h += -0.22 * np.clip(1 - dd ** 2, 0, 1) ** 1.5 + 0.07 * np.exp(-((dd - 1) / 0.3) ** 2)
    gy, gx = np.gradient(h)
    nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    L = np.array([-0.55, -0.55, 0.63])
    bump = np.clip(-(gx * L[0] + gy * L[1]) * s * 0.06, -0.5, 0.5)
    light = np.clip(L[0] * nx * 2 + L[1] * ny * 2 + L[2] * nz, 0, 1) + bump * nz
    base = [(0, (38, 30, 28)), (0.45, (78, 62, 52)), (0.75, (108, 88, 72)), (1, (140, 118, 98))] if not cold else \
           [(0, (48, 46, 52)), (0.45, (90, 86, 90)), (0.75, (125, 118, 115)), (1, (165, 158, 150))]
    col = colormap(n, base) * (0.08 + 0.85 * np.clip(light, 0, 1.2)[..., None] ** 1.4)
    if hot:                                              # brasa nas rachaduras e na borda
        crack = np.clip((0.42 - n) / 0.12, 0, 1) * (light < 0.5)
        rim = np.clip((rr - 0.8) / 0.2, 0, 1) * np.clip((nx + ny + 0.4) / 0.8, 0, 1)
        heat = np.clip(crack * 0.6 + rim, 0, 1)[..., None]
        col = col * (1 - heat) + np.array([255, 140, 40], np.float32) * heat
    a = np.clip((1 - rr) * r * 1.2, 0, 1)
    img = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    out = Image.fromarray(img, "RGBA").resize((2 * r, 2 * r), Image.LANCZOS)
    _RK[key] = out; return out

_HC = {}
def heat_cap(r, ang):
    """crescente incandescente na frente da rocha (lado contrário da cauda), sem girar com ela."""
    key = (r, int(ang))
    if key in _HC: return _HC[key]
    s = int(r * 2.5); yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    nx, ny = (xx - s / 2) / r, (yy - s / 2) / r; rr = np.sqrt(nx ** 2 + ny ** 2)
    fx_, fy_ = -math.cos(math.radians(ang)), math.sin(math.radians(ang))
    front = np.clip((nx * fx_ + ny * fy_) / max(rr.max(), 1e-3) * 1.6 + 0.15, 0, 1)
    ring = np.exp(-((rr - 0.95) / 0.12) ** 2) + 0.5 * np.clip(1 - rr, 0, 1) * 0.3
    a = np.clip(ring * front * 1.4, 0, 1)
    col = colormap(a, [(0, (200, 60, 20)), (0.5, (255, 150, 50)), (1, (255, 240, 190))])
    img = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(max(1, r * 0.05)))
    _HC[key] = img; return img

# ---------- cauda de fogo com turbulência ----------
_FT = fbm(256, 1024, 5, 33, base=8); _FT2 = fbm(256, 1024, 4, 34, base=24)
FIRE = [(0, (40, 30, 30)), (0.12, (90, 50, 40)), (0.25, (200, 50, 20)), (0.45, (255, 120, 30)), (0.7, (255, 200, 80)), (0.88, (255, 245, 200)), (1, (255, 255, 255))]
def plume(r, T, ang, length=8.0, width=2.6, smoke=True):
    """devolve (sprite, (hx, hy)) — hx,hy = onde fica a cabeça (o centro da rocha) no sprite."""
    Lw, Hh = int(r * length), int(r * width * 2)
    yy, xx = np.mgrid[0:Hh, 0:Lw].astype(np.float32)
    u = xx / Lw; v = (yy - Hh / 2) / (Hh / 2)
    wid = (0.42 + 0.58 * np.sqrt(np.clip(u, 0, 1))) * (1 - 0.35 * u)
    ix = ((u * 520 * (Lw / 1000 + 0.6) + T * 900) % 1024).astype(np.int32); iy = ((v * 70 + 128) % 256).astype(np.int32)
    ix2 = ((u * 260 + T * 500) % 1024).astype(np.int32)
    turb = 0.55 * _FT[iy, ix] + 0.45 * _FT2[iy, ix2]
    vv = v + 0.35 * u * (turb - 0.5)
    core = np.exp(-(vv / wid) ** 2 * 2.2)
    dens = core * (1 - u) ** 1.25 * (0.45 + 0.9 * turb)
    dens *= np.clip(xx / (r * 0.6), 0, 1) ** 0.5 + 0.0
    temp = np.clip(dens * (1.25 - u * 0.9) * 1.25, 0, 1)
    col = colormap(temp, FIRE)
    a = np.clip(dens * 2.2, 0, 1)
    if not smoke: a *= np.clip(temp * 3, 0, 1)
    img = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    spr = Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(max(1, r * 0.04)))
    spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    hx = spr.width / 2 - Lw / 2 * c; hy = spr.height / 2 + Lw / 2 * s_
    return spr, (hx, hy)

_RAD = {}
def glow(r, col, s=0.8, p=1.6):
    k = (max(4, int(r / 4) * 4), col, s, p)
    if k not in _RAD:
        R = k[0]; yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32)
        d = np.sqrt((xx - R) ** 2 + (yy - R) ** 2) / R
        a = np.clip(1 - d, 0, 1) ** p * s
        img = np.zeros((2 * R, 2 * R, 4), np.uint8); img[..., :3] = col; img[..., 3] = (a * 255).astype(np.uint8)
        _RAD[k] = Image.fromarray(img, "RGBA")
    return _RAD[k]

def paste_at(im, spr, x, y, alpha=1.0):
    if alpha < 0.999:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda q: int(q * alpha)))
    im.alpha_composite(spr, (int(x), int(y))) if 0 <= x and 0 <= y else _paste_clip(im, spr, int(x), int(y))

def _paste_clip(im, spr, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    if x0 >= spr.width or y0 >= spr.height: return
    im.alpha_composite(spr.crop((x0, y0, spr.width, spr.height)), (x + x0, y + y0))

def meteor_hd(im, x, y, r, T, ang=35, hot=0.0, embers=True, seed=4):
    """meteoro bonito: fogo turbulento atrás (ang = direção da cauda), brilho, rocha com crateras, faíscas."""
    r = max(10, int(round(r / 5) * 5))
    spr, (hx, hy) = plume(r, T, ang)
    paste_at(im, spr, x - hx, y - hy)
    dx, dy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    g = glow(r * 2.6, (255, 150, 60), 0.75, 1.7); im.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2))) if x - g.width / 2 >= 0 and y - g.height / 2 >= 0 else _paste_clip(im, g, int(x - g.width / 2), int(y - g.height / 2))
    rk = rock_hd(r, seed, hot=False).rotate(T * 25, resample=Image.BICUBIC)
    paste_at(im, rk, x - rk.width / 2, y - rk.height / 2)
    paste_at(im, heat_cap(r, ang), x - r * 1.25, y - r * 1.25)          # frente em brasa (lado oposto da cauda)
    if hot > 0:
        hw = glow(r * 1.5, (255, 250, 235), hot, 1.2); paste_at(im, hw, x - hw.width / 2, y - hw.height / 2)
    if embers:
        rnd = random.Random(seed); px, py = -dy, dx
        for j in range(int(10 + r / 10)):
            ph = (T * rnd.uniform(0.8, 1.6) + rnd.random()) % 1
            dist = r * (0.8 + 7 * ph); off = r * rnd.uniform(-1.2, 1.2) * (0.3 + ph)
            ex, ey = x + dx * dist + px * off, y + dy * dist + py * off
            s_ = max(2, r * 0.09 * (1 - ph))
            e = glow(s_ * 3, (255, 190, 90), 0.9 * (1 - ph), 1.5); paste_at(im, e, ex - e.width / 2, ey - e.height / 2)

# ---------- dinossauro (saurópode) ----------
_DINO = {}
def sauropod(w=900, flip=False, col_top=(70, 60, 55), col_bot=(35, 28, 30)):
    key = (w, flip, col_top)
    if key in _DINO: return _DINO[key]
    h = int(w * 0.75)
    def draw(d, lay, k):
        S = w * k / 900; F = (255, 255, 255, 255)
        def P(x, y): return (x * S, y * S)
        d.ellipse([*P(300, 330), *P(640, 520)], fill=F)                         # corpo
        tube(d, curve(P(580, 400), P(700, 250), P(780, 70), 50), 60 * S, 26 * S, F)   # pescoço
        d.ellipse([*P(745, 40), *P(845, 100)], fill=F)                            # cabeça
        tube(d, curve(P(330, 420), P(160, 470), P(20, 560), 60), 70 * S, 6 * S, F)     # cauda
        for lx, ly in ((360, 470), (430, 480), (560, 470), (620, 465)):         # pernas
            d.rounded_rectangle([*P(lx - 30, ly - 20), *P(lx + 30, 640)], int(26 * S), fill=F)
    m = ss(w, h, draw).getchannel("A")
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    spr = shade_mask(m, col_top, col_bot, seed=5, tex=0.35, rim=(255, 190, 120))
    dd = ImageDraw.Draw(spr)                                                     # olho
    ex = (w * (0.888 if not flip else 0.112)); dd.ellipse([ex - w * 0.008, h * 0.085, ex + w * 0.008, h * 0.1], fill=(20, 10, 10))
    _DINO[key] = spr; return spr

_PALM = {}
def palm(h=700, seed=1, col=(30, 70, 40)):
    key = (h, seed)
    if key in _PALM: return _PALM[key]
    w = int(h * 0.9)
    def draw(d, lay, k):
        S = h * k / 700; rnd = random.Random(seed)
        top = (w * k / 2 + 30 * S, 120 * S)
        tube(d, curve((w * k / 2, 700 * S), (w * k / 2 - 40 * S, 400 * S), top, 40), 26 * S, 16 * S, (90, 60, 40, 255))
        for j in range(9):
            a = -math.pi + j * math.pi / 8 + rnd.uniform(-0.15, 0.15); L = rnd.uniform(240, 320) * S
            mid = (top[0] + math.cos(a) * L * 0.55, top[1] + math.sin(a) * L * 0.55 - 60 * S)
            end = (top[0] + math.cos(a) * L, top[1] + math.sin(a) * L * 0.6 + 120 * S)
            pts = curve(top, mid, end, 30)
            for i, (x, y) in enumerate(pts[3:], 3):
                ll = 46 * S * math.sin(math.pi * i / len(pts))
                for sg in (-1, 1): d.line([x, y, x + sg * ll * 0.4, y + ll], fill=col + (255,), width=max(2, int(7 * S)))
            tube(d, pts, 7 * S, 2 * S, col + (255,))
    spr = ss(w, h, draw); _PALM[key] = spr; return spr

# ---------- onda gigante ----------
_WT = fbm(512, 512, 5, 41, base=10)
def tsunami(im, T, crest_x, base, amp, y_top=0):
    """onda gigante em numpy: corpo azul com profundidade, crista turquesa, espuma com ruído e respingos."""
    Hh = im.height - y_top; yy, xx = np.mgrid[0:Hh, 0:im.width].astype(np.float32); yy += y_top
    prof = base - amp * np.exp(-((xx[0] - crest_x) / 360) ** 2) - 18 * np.sin(xx[0] / 70 + T * 3)
    depth = yy - prof[None, :]
    inside = depth > 0
    n = _WT[(yy.astype(np.int32) + int(T * 40)) % 512, (xx.astype(np.int32) + int(T * 90)) % 512]
    t = np.clip(depth / 420, 0, 1)
    col = colormap(1 - t, [(0, (8, 36, 80)), (0.55, (20, 90, 150)), (0.85, (50, 170, 200)), (1, (150, 235, 235))]) * (0.85 + 0.3 * n)[..., None]
    foam = np.clip(1 - depth / (26 + 30 * n), 0, 1) * inside
    streak = np.clip((n - 0.62) * 5, 0, 1) * np.clip(1 - depth / 260, 0, 1)
    f = np.clip(foam + streak * 0.7, 0, 1)[..., None]
    col = col * (1 - f) + np.array([240, 252, 255]) * f
    a = np.clip(depth * 0.8, 0, 1)
    img = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    im.alpha_composite(Image.fromarray(img, "RGBA"), (0, y_top))
    rnd = random.Random(3); d = ImageDraw.Draw(im)
    for j in range(70):                                                  # respingos na crista
        x = crest_x + rnd.uniform(-420, 420); ph = (T * rnd.uniform(0.6, 1.2) + rnd.random()) % 1
        y0 = base - amp * math.exp(-((x - crest_x) / 360) ** 2)
        y = y0 - 140 * ph * rnd.uniform(0.5, 1.4); r = 3 + 6 * (1 - ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 250, 255, int(220 * (1 - ph))))

# ---------- cratera vista de cima/de lado ----------
_CR = {}
def crater_scene(seed=3):
    if seed in _CR: return _CR[seed]
    W, H = 1080, 1920
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hor = 760
    n = fbm(H // 2, W // 2, 6, seed, base=5); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    persp = np.clip((yy - hor) / (H - hor), 0.001, 1)
    cx, cy, a_, b_ = 540, 1150, 470, 210
    rr = np.sqrt(((xx - cx) / a_) ** 2 + ((yy - cy) / b_) ** 2)
    h = -1.0 * np.clip(1 - rr ** 2, 0, 1) ** 0.8 + 0.35 * np.exp(-((rr - 1.0) / 0.16) ** 2) + 0.12 * np.exp(-((rr - 1.3) / 0.5) ** 2)
    h += 0.06 * (n - 0.5)
    gy, gx = np.gradient(h)
    light = np.clip(0.75 - gy * 260 - gx * 60, 0.15, 1.4)
    col = colormap(n, [(0, (70, 45, 35)), (0.5, (120, 82, 58)), (1, (165, 120, 85))]) * light[..., None]
    col *= (0.55 + 0.45 * persp)[..., None]
    lava = np.clip(1 - rr / 0.55, 0, 1) ** 1.2
    lc = colormap(np.clip(lava * (0.7 + 0.5 * n), 0, 1), [(0, (120, 20, 5)), (0.4, (230, 80, 20)), (0.75, (255, 170, 50)), (1, (255, 240, 170))])
    col = col * (1 - lava[..., None]) + lc * lava[..., None]
    sky = colormap(np.clip(yy / hor, 0, 1), [(0, (25, 10, 30)), (0.7, (110, 40, 40)), (1, (230, 110, 60))])
    m = (yy < hor + 6 * np.sin(xx / 50) + 20 * (n - 0.5))[..., None]
    col = np.where(m, sky, col)
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    _CR[seed] = img; return img

# ---------- bomba brilhante (ícone) ----------
_BOMB = {}
def bomb_icon(s=100):
    if s in _BOMB: return _BOMB[s]
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32); R = s * 0.38; cx, cy = s * 0.5, s * 0.58
    nx, ny = (xx - cx) / R, (yy - cy) / R; rr = np.sqrt(nx ** 2 + ny ** 2)
    nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); light = np.clip(-0.5 * nx - 0.6 * ny + 0.6 * nz, 0, 1)
    spec = np.clip((light - 0.85) / 0.15, 0, 1) ** 2
    col = np.array([45, 48, 60], np.float32) * (0.35 + 0.9 * light[..., None]) + 255 * spec[..., None]
    a = np.clip((1 - rr) * R, 0, 1)
    img = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    def draw(d, lay, k):
        d.rounded_rectangle([s * k * 0.4, s * k * 0.12, s * k * 0.6, s * k * 0.26], int(s * k * 0.04), fill=(120, 120, 135, 255))
        pts = curve((s * k * 0.5, s * k * 0.13), (s * k * 0.62, s * k * 0.0), (s * k * 0.74, s * k * 0.08), 20)
        tube(d, pts, s * k * 0.022, s * k * 0.018, (210, 180, 130, 255))
    top = ss(s, s, draw); top.alpha_composite(img)
    _BOMB[s] = top; return top

# ---------- planta ----------
def plant_hd(wilt, T, s=1.0):
    w, h = int(520 * s), int(760 * s)
    g = (int(60 + 90 * wilt), int(190 - 80 * wilt), int(80 - 30 * wilt))
    def draw(d, lay, k):
        S = s * k; x0, y0 = w * k / 2, 560 * S
        pts = []
        for i in range(30):
            t = i / 29; a = wilt * 1.7 * t ** 2
            pts.append((x0 + 150 * S * math.sin(a) + 3 * S * math.sin(T * 2), y0 - 420 * S * t + 150 * S * (1 - math.cos(a)) * t))
        tube(d, pts, 12 * S, 7 * S, g + (255,))
        for idx, sg in ((8, -1), (13, 1), (18, -1), (23, 1), (29, 1)):
            px, py = pts[idx]; L = 130 * S * (1 - idx / 45); droop = 0.35 + wilt * 1.2
            end = (px + sg * L * math.cos(droop), py + L * math.sin(droop) - (1 - wilt) * 40 * S)
            mid = ((px + end[0]) / 2, (py + end[1]) / 2 - 50 * S * (1 - wilt))
            lp = curve((px, py), mid, end, 24)
            for i, (x, y) in enumerate(lp):
                rr = 30 * S * math.sin(math.pi * i / (len(lp) - 1)) + 1
                d.ellipse([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], fill=g + (255,))
            d.line(lp, fill=(max(0, g[0] - 30), max(0, g[1] - 50), max(0, g[2] - 30), 255), width=max(1, int(3 * S)))
        d.polygon([(x0 - 130 * S, y0), (x0 + 130 * S, y0), (x0 + 100 * S, y0 + 190 * S), (x0 - 100 * S, y0 + 190 * S)], fill=(165, 85, 50, 255))
        d.rounded_rectangle([x0 - 145 * S, y0 - 10 * S, x0 + 145 * S, y0 + 35 * S], int(12 * S), fill=(190, 100, 60, 255))
        d.ellipse([x0 - 120 * S, y0 - 14 * S, x0 + 120 * S, y0 + 14 * S], fill=(80, 50, 35, 255))
    return ss(w, h, draw, 2)

# ---------- nave DART ----------
_SC = {}
def dart_ship(s=1.0):
    if s in _SC: return _SC[s]
    w, h = int(520 * s), int(220 * s)
    def draw(d, lay, k):
        S = s * k; cx, cy = w * k / 2, h * k / 2
        for sg in (-1, 1):
            x0 = cx + sg * 70 * S; x1 = cx + sg * 250 * S
            d.rounded_rectangle([min(x0, x1), cy - 38 * S, max(x0, x1), cy + 38 * S], int(6 * S), fill=(30, 50, 110, 255), outline=(150, 190, 255, 255), width=int(3 * S))
            for j in range(1, 6):
                xx = x0 + sg * j * 30 * S; d.line([xx, cy - 38 * S, xx, cy + 38 * S], fill=(90, 130, 220, 255), width=int(2 * S))
            d.line([min(x0, x1), cy, max(x0, x1), cy], fill=(90, 130, 220, 255), width=int(2 * S))
        d.rounded_rectangle([cx - 62 * S, cy - 70 * S, cx + 62 * S, cy + 70 * S], int(14 * S), fill=(200, 170, 80, 255))
        d.rounded_rectangle([cx - 62 * S, cy - 70 * S, cx - 10 * S, cy + 70 * S], int(14 * S), fill=(235, 205, 110, 255))
        d.ellipse([cx - 30 * S, cy - 30 * S, cx + 30 * S, cy + 30 * S], fill=(230, 230, 240, 255))
        d.ellipse([cx - 18 * S, cy - 18 * S, cx + 18 * S, cy + 18 * S], fill=(40, 45, 70, 255))
        d.line([cx + 40 * S, cy - 70 * S, cx + 60 * S, cy - 105 * S], fill=(200, 200, 210, 255), width=int(5 * S))
    spr = ss(w, h, draw); _SC[s] = spr; return spr

# ---------- onda gigante quebrando (curvada, com tubo, espuma e respingos) ----------
_WN = fbm(400, 1080, 5, 52, base=12)
def big_wave(im, T, cx, amp, y0=1330):
    """desenha uma onda quebrando para a direita: costas suaves, crista curvada (lábio), tubo vazado, face e espuma.
    cx = x da crista; amp = altura acima do nível do mar y0."""
    Wd, Hc = im.width, im.height
    top = y0 - amp
    def C(p0, p1, p2, n=40): return curve(p0, p1, p2, n)
    pts = [(-60, y0)] + C((-60, y0), (cx - 520, y0 - amp * 0.35), (cx - 40, top)) \
        + C((cx - 40, top), (cx + 200, top - amp * 0.08), (cx + 300, top + amp * 0.3)) \
        + C((cx + 300, top + amp * 0.3), (cx + 170, top + amp * 0.12), (cx + 120, top + amp * 0.45)) \
        + C((cx + 120, top + amp * 0.45), (cx + 150, y0 - amp * 0.05), (cx + 420, y0)) + [(Wd + 60, y0), (Wd + 60, Hc), (-60, Hc)]
    pts = [(x + 6 * math.sin(y / 40 + T * 4), y) for x, y in pts]
    m = Image.new("L", (Wd, Hc), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    ma = np.asarray(m).astype(np.float32) / 255
    yy, xx = np.mgrid[0:Hc, 0:Wd].astype(np.float32)
    t = np.clip((yy - top) / max(1, (y0 + 250 - top)), 0, 1)
    n = _WN[((yy * 0.5 + T * 30).astype(np.int32)) % 400, ((xx * 0.6 - T * 160).astype(np.int32)) % 1080]
    streak = _WN[((yy * 2.4).astype(np.int32)) % 400, ((xx * 0.35 - T * 60).astype(np.int32)) % 1080]
    col = colormap(1 - t, [(0, (6, 30, 70)), (0.45, (14, 75, 135)), (0.75, (30, 140, 180)), (0.92, (90, 210, 215)), (1, (170, 240, 235))])
    face = np.clip((xx - cx) / 300, 0, 1) * np.clip(1 - (yy - top) / (amp * 1.1 + 1), 0, 1)       # luz atravessando a face
    col = col * (1 - 0.5 * face[..., None]) + np.array([60, 220, 200]) * 0.5 * face[..., None]
    col *= (0.82 + 0.3 * n + 0.12 * streak)[..., None]
    blur = np.asarray(m.filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255
    edge = np.clip((ma - blur) * 3.2, 0, 1) * (yy < y0 - 10)
    foam = np.clip(edge * (0.6 + 0.8 * n), 0, 1)
    whitewater = np.clip(1 - np.hypot((xx - cx - 330) / 260, (yy - y0) / 70), 0, 1) * (0.5 + n)
    seafoam = np.clip((streak - 0.6) * 4, 0, 1) * (yy > y0) * np.clip(1 - (yy - y0) / 400, 0, 1)
    f = np.clip(foam + whitewater + seafoam * 0.6, 0, 1)[..., None]
    col = col * (1 - f) + np.array([240, 250, 255]) * f
    img = np.dstack([np.clip(col, 0, 255), ma * 255]).astype(np.uint8)
    im.alpha_composite(Image.fromarray(img, "RGBA"))
    rnd = random.Random(7); d = ImageDraw.Draw(im)
    for j in range(90):                                                   # respingos do lábio e da arrebentação
        ph = (T * rnd.uniform(0.5, 1.1) + rnd.random()) % 1
        if j % 2: x0, y_ = cx + rnd.uniform(-60, 300), top + amp * rnd.uniform(0, 0.3)
        else: x0, y_ = cx + 330 + rnd.uniform(-240, 240), y0 - 10
        x = x0 + 120 * ph * rnd.uniform(0.2, 1); y = y_ - 220 * ph * rnd.uniform(0.3, 1) + 260 * ph * ph
        r = 3 + 7 * (1 - ph); d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 252, 255, int(230 * (1 - ph))))
    for j in range(6):                                                    # névoa na arrebentação
        g = glow(160, (230, 245, 255), 0.35, 1.4); paste_at(im, g, cx + 200 + j * 60 - 160 + 20 * math.sin(T * 2 + j), y0 - 120 - 160)

# ---------- TIGRE (02/12, pedido do @Dennisrj0) ----------
# tiger_hd: de perfil (olhando para a direita), filhote (cub=True) ou adulto, poses stand/crouch/pounce/walk.
# tiger_face: cara de frente (closes e capa), com olhos que podem brilhar no escuro e boca rosnando.
def _edge_dark(mask, w_px, col=(45, 20, 10)):
    """contorno escuro por dentro da silhueta (deixa o sprite legível em qualquer fundo)."""
    m = np.asarray(mask).astype(np.float32) / 255
    er = np.asarray(mask.filter(ImageFilter.MinFilter(max(3, int(w_px) | 1)))).astype(np.float32) / 255
    e = np.clip(m - er, 0, 1)
    img = np.zeros(m.shape + (4,), np.uint8); img[..., :3] = col; img[..., 3] = (e * 230).astype(np.uint8)
    return Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(0.8))

def _clip(lay, mask):
    a = np.asarray(lay.getchannel("A")).astype(np.float32) * (np.asarray(mask).astype(np.float32) / 255)
    lay.putalpha(Image.fromarray(a.astype(np.uint8))); return lay

def _stripe(d, x, y, ang, L, r0, S, bend=0.25):
    """listra que afina: começa grossa em (x,y) e vai na direção ang (graus) por L."""
    a = math.radians(ang); ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    mx, my = (x + ex) / 2 - bend * L * math.sin(a), (y + ey) / 2 + bend * L * math.cos(a)
    tube(d, curve((x, y), (mx, my), (ex, ey), max(30, int(L / max(1.0, S) / 1.5))), r0 * S, 1.2 * S, (20, 12, 10, 255))

_TG = {}
def tiger_hd(w=800, cub=False, pose="stand", flip=False, blink=False, T=0.0):
    """w = largura do sprite. pose: stand | crouch | pounce | walk (walk usa T para mexer as patas)."""
    ph = round((T * 2.2) % 1, 2) if pose == "walk" else 0
    key = (int(w), cub, pose, flip, blink, ph)
    if key in _TG: return _TG[key]
    CW, CH = 1100, 760; h = int(w * CH / CW)
    sw = math.sin(ph * 2 * math.pi)
    if cub:
        body = (380, 360, 700, 560); head = (790, 330, 150); legY = 690; tail = [(400, 450), (260, 430), (230, 300)]
        near = [((450, 520), (440, legY)), ((640, 520), (650, legY))]; far = [((500, 520), (510, legY)), ((690, 515), (700, legY))]
        legr = (50, 42); ear_r = 46
    else:
        dy = 90 if pose == "crouch" else 0
        body = (260, 245 + dy, 760, 495 + dy); head = (850, 250 + dy * 1.4, 118); legY = 700; tail = [(250, 330 + dy), (110, 300), (60, 150)]
        if pose == "pounce":
            body = (240, 230, 790, 460); head = (880, 220, 112)
            near = [((330, 420), (130, 560)), ((680, 380), (930, 470))]; far = [((380, 420), (190, 600)), ((720, 370), (980, 420))]
        elif pose == "crouch":
            near = [((320, 520), (300, legY)), ((660, 520), (720, legY))]; far = [((380, 520), (390, legY)), ((720, 510), (790, legY))]
        else:
            near = [((320, 390), (300 + 40 * sw, legY)), ((650, 380), (660 - 40 * sw, legY))]
            far = [((380, 390), (385 - 40 * sw, legY)), ((705, 380), (715 + 40 * sw, legY))]
        legr = (78, 38); ear_r = 34
    hx, hy, hr = head
    def shape(d, k, which):
        S = w * k / CW
        def P(x, y): return (x * S, y * S)
        F = (255, 255, 255, 255)
        if which == "far":
            for (a, b) in far:
                tube(d, curve(P(*a), P((a[0] + b[0]) / 2 + 10, (a[1] + b[1]) / 2), P(*b), 30), legr[0] * S, legr[1] * S, F)
                d.ellipse([*P(b[0] - 44, b[1] - 30), *P(b[0] + 56, b[1] + 12)], fill=F)
            return
        tube(d, curve(P(*tail[0]), P(*tail[1]), P(*tail[2]), 50), 24 * S, 15 * S, F)
        d.ellipse([*P(body[0], body[1]), *P(body[2], body[3])], fill=F)
        d.ellipse([*P(body[0] - 10, body[1] + 20), *P(body[0] + 200, body[3] + 30)], fill=F)        # quadril
        d.ellipse([*P(body[2] - 190, body[1] - 20), *P(body[2] + 40, body[3])], fill=F)            # peito
        for (a, b) in near:
            tube(d, curve(P(*a), P((a[0] + b[0]) / 2 - 10, (a[1] + b[1]) / 2), P(*b), 30), legr[0] * S, legr[1] * S, F)
            d.ellipse([*P(b[0] - 46, b[1] - 32), *P(b[0] + 60, b[1] + 12)], fill=F)
        tube(d, curve(P(body[2] - 80, body[1] + 70), P(hx - hr * 0.6, hy + hr * 0.4), P(hx, hy), 20), hr * 0.75 * S, hr * 0.8 * S, F)   # pescoço
        d.ellipse([*P(hx - hr, hy - hr * 0.92), *P(hx + hr, hy + hr * 0.92)], fill=F)
        d.ellipse([*P(hx - hr * 1.05, hy - hr * 0.1), *P(hx + hr * 0.5, hy + hr * 1.0)], fill=F)       # bochecha
        d.ellipse([*P(hx + hr * 0.25, hy - hr * 0.05), *P(hx + hr * 1.35, hy + hr * 0.7)], fill=F)    # focinho
        for ex in (-0.55, 0.05):
            d.ellipse([*P(hx + ex * hr - ear_r, hy - hr * 0.95 - ear_r), *P(hx + ex * hr + ear_r, hy - hr * 0.95 + ear_r)], fill=F)
    def white(d, k):
        S = w * k / CW
        def P(x, y): return (x * S, y * S)
        F = (255, 255, 255, 255)
        d.ellipse([*P(body[0] + 120, body[3] - 55), *P(body[2] - 60, body[3] + 40)], fill=F)               # barriga
        d.ellipse([*P(body[2] - 110, body[1] + 120), *P(body[2] + 30, body[3] - 10)], fill=F)               # peito
        d.ellipse([*P(hx - hr * 0.6, hy + hr * 0.25), *P(hx + hr * 0.45, hy + hr * 1.0)], fill=F)         # bochecha
        d.ellipse([*P(hx + hr * 0.45, hy + hr * 0.2), *P(hx + hr * 1.38, hy + hr * 0.72)], fill=F)        # focinho
        d.ellipse([*P(hx + hr * 0.15, hy - hr * 0.5), *P(hx + hr * 0.6, hy - hr * 0.25)], fill=F)          # sobrancelha
    def stripes(d, k):
        S = w * k / CW; rnd = random.Random(11)
        x0, x1, yt = body[0] + 70, body[2] - 110, body[1] - 10
        n = 7 if cub else 10
        for i in range(n):
            x = x0 + (x1 - x0) * i / (n - 1) + rnd.uniform(-12, 12)
            L = (body[3] - body[1]) * rnd.uniform(0.42, 0.62); _stripe(d, x * S, yt * S, 95 + rnd.uniform(-12, 12), L * S, 15 if cub else 17, S, rnd.uniform(-0.3, 0.3))
        for (a, b) in near + far:                                              # patas
            for t in (0.35, 0.6):
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                la = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90
                _stripe(d, (x - 60 * math.cos(math.radians(la))) * S, (y - 60 * math.sin(math.radians(la))) * S, la, 75 * S, 10, S, 0.1)
        for t in (0.25, 0.45, 0.65, 0.85):                                     # rabo
            x, y = curve(tail[0], tail[1], tail[2], 21)[int(t * 20)]
            _stripe(d, (x - 30) * S, (y - 30) * S, 45, 70 * S, 12, S, 0.0)
        tx, ty = tail[2]; d.ellipse([*((tx - 22) * S, (ty - 26) * S), *((tx + 22) * S, (ty + 14) * S)], fill=(20, 12, 10, 255))
        for j, (dx, ang) in enumerate(((-0.15, 80), (0.1, 95), (-0.4, 70))):    # testa
            _stripe(d, (hx + dx * hr) * S, (hy - hr * 0.78) * S, ang, hr * 0.3 * S, 8, S, 0.1)
        for j in range(3):                                                    # bochecha
            _stripe(d, (hx - hr * 0.95) * S, (hy + hr * (0.05 + 0.22 * j)) * S, -8 + 10 * j, hr * 0.5 * S, 10, S, 0.15)
    def detail(d, k):
        S = w * k / CW
        def P(x, y): return (x * S, y * S)
        for ex in (-0.55, 0.05):                                              # orelha (preta com mancha branca)
            cx_, cy_ = hx + ex * hr, hy - hr * 0.95; rr = ear_r * 0.55
            d.pieslice([*P(cx_ - rr, cy_ - rr * 0.7), *P(cx_ + rr, cy_ + rr * 1.1)], 180, 360, fill=(60, 30, 20, 255))
            d.pieslice([*P(cx_ - rr * 0.6, cy_ - rr * 0.3), *P(cx_ + rr * 0.6, cy_ + rr * 0.9)], 180, 360, fill=(245, 225, 200, 255))
        ex_, ey_ = hx + hr * 0.42, hy - hr * 0.12; er = hr * (0.2 if cub else 0.16)
        if blink:
            d.line([*P(ex_ - er, ey_), *P(ex_ + er, ey_)], fill=(25, 12, 8, 255), width=int(7 * S))
        else:
            d.ellipse([*P(ex_ - er * 1.25, ey_ - er), *P(ex_ + er * 1.25, ey_ + er)], fill=(25, 12, 8, 255))
            d.ellipse([*P(ex_ - er, ey_ - er * 0.78), *P(ex_ + er, ey_ + er * 0.78)], fill=(250, 200, 60, 255))
            d.ellipse([*P(ex_ - er * 0.1, ey_ - er * 0.6), *P(ex_ + er * 0.55, ey_ + er * 0.6)], fill=(20, 10, 5, 255))
            d.ellipse([*P(ex_ + er * 0.05, ey_ - er * 0.55), *P(ex_ + er * 0.3, ey_ - er * 0.25)], fill=(255, 255, 255, 255))
        nx_, ny_ = hx + hr * 1.3, hy + hr * 0.2                                   # nariz
        d.ellipse([*P(nx_ - hr * 0.2, ny_ - hr * 0.12), *P(nx_ + hr * 0.08, ny_ + hr * 0.12)], fill=(200, 110, 110, 255))
        d.ellipse([*P(nx_ - hr * 0.12, ny_ - hr * 0.1), *P(nx_ + hr * 0.08, ny_ + hr * 0.02)], fill=(60, 25, 25, 255))
        d.line([*P(nx_ - hr * 0.06, ny_ + hr * 0.1), *P(nx_ - hr * 0.1, ny_ + hr * 0.36), *P(nx_ - hr * 0.4, ny_ + hr * 0.45)], fill=(40, 20, 15, 255), width=int(6 * S))
        for j in range(3):
            y_ = ny_ + hr * (0.2 + 0.1 * j)
            for i in range(3): d.ellipse([*P(nx_ - hr * (0.35 + 0.1 * i) - 4, y_ - 4), *P(nx_ - hr * (0.35 + 0.1 * i) + 4, y_ + 4)], fill=(70, 40, 30, 255))
    K = 3
    def mk(fn):
        lay = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), K)
        return lay.resize((w, h), Image.LANCZOS)
    farm = mk(lambda d, k: shape(d, k, "far")).getchannel("A")
    nearm = mk(lambda d, k: shape(d, k, "near")).getchannel("A")
    out = shade_mask(farm, (190, 100, 35), (150, 70, 20), seed=3, tex=0.25)
    out.alpha_composite(_clip(mk(stripes), farm))
    out.alpha_composite(_edge_dark(farm, w / 170))
    body_l = shade_mask(nearm, (250, 160, 55), (215, 105, 30), seed=7, tex=0.28)
    wl = _clip(mk(white), nearm); wa = np.asarray(wl.getchannel("A")).astype(np.float32)
    wl = shade_mask(Image.fromarray(wa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 300)), (255, 252, 245), (225, 215, 205), seed=9, tex=0.12)
    body_l.alpha_composite(wl)
    body_l.alpha_composite(_clip(mk(stripes), nearm))
    body_l.alpha_composite(_clip(mk(detail), nearm))
    body_l.alpha_composite(_edge_dark(nearm, w / 150))
    out.alpha_composite(body_l)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    if len(_TG) > 120: _TG.clear()
    _TG[key] = out; return out

_TF = {}
def tiger_face(s=700, snarl=0.0, glow_eyes=False, blink=False):
    """cara de tigre de frente. snarl 0..1 abre a boca e mostra as presas; glow_eyes = olhos acesos (cena escura)."""
    key = (int(s), round(snarl, 1), glow_eyes, blink)
    if key in _TF: return _TF[key]
    K = 3; c = s / 2
    def P(x, y, k): return (x * s * k, y * s * k)
    def mk(fn):
        lay = Image.new("RGBA", (s * K, s * K), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), K)
        return lay.resize((s, s), Image.LANCZOS)
    F = (255, 255, 255, 255)
    def shape(d, k):
        d.ellipse([*P(0.14, 0.16, k), *P(0.86, 0.84, k)], fill=F)
        for sg in (-1, 1):                                                    # juba das bochechas, em pontas
            pts = []
            for i in range(9):
                t = i / 8; yy = 0.42 + 0.42 * t
                r = 0.38 + (0.08 if i % 2 else 0.0) - 0.08 * t * t
                pts.append((0.5 + sg * r, yy))
            pts = [(0.5, 0.4)] + pts + [(0.5, 0.9)]
            d.polygon([P(x, y, k) for x, y in pts], fill=F)
            d.ellipse([*P(0.5 + sg * 0.27 - 0.12, 0.1, k), *P(0.5 + sg * 0.27 + 0.12, 0.34, k)], fill=F)   # orelha
    def white(d, k):
        for sg in (-1, 1):
            d.ellipse([*P(0.5 + sg * 0.07 - 0.12, 0.56, k), *P(0.5 + sg * 0.07 + 0.12, 0.76, k)], fill=F)   # focinho
            d.ellipse([*P(0.5 + sg * 0.14 - 0.07, 0.33, k), *P(0.5 + sg * 0.14 + 0.07, 0.39, k)], fill=F)   # sobrancelha
            pts = [(0.5 + sg * 0.22, 0.6), (0.5 + sg * 0.44, 0.62), (0.5 + sg * 0.4, 0.74), (0.5 + sg * 0.3, 0.8), (0.5, 0.86)]
            d.polygon([P(x, y, k) for x, y in pts], fill=F)
        d.ellipse([*P(0.4, 0.7, k), *P(0.6, 0.86, k)], fill=F)
    def stripes(d, k):
        S = s * k / 700
        for dx, L in ((0, 0.12), (-0.05, 0.1), (0.05, 0.1)):
            _stripe(d, *P(0.5 + dx, 0.17, k), 90 + dx * 300, L * s * k, 12, S, 0.0)
        for sg in (-1, 1):
            for j, (y, L) in enumerate(((0.24, 0.09), (0.29, 0.07))):
                _stripe(d, *P(0.5 + sg * 0.08, y, k), 90 - sg * 50, L * s * k, 10, S, 0.1 * sg)
            for j in range(3):
                y = 0.5 + 0.08 * j
                _stripe(d, *P(0.5 + sg * 0.47, y, k), 90 - sg * (85 - 6 * j), 0.15 * s * k, 13, S, 0.15 * sg)
            _stripe(d, *P(0.5 + sg * 0.36, 0.25, k), 90 + sg * 40, 0.1 * s * k, 11, S, 0.1)
    def detail(d, k):
        S = s * k / 700
        for sg in (-1, 1):
            ox = 0.5 + sg * 0.27                                              # orelha
            d.ellipse([*P(ox - 0.06, 0.16, k), *P(ox + 0.06, 0.3, k)], fill=(70, 35, 25, 255))
            d.ellipse([*P(ox - 0.04, 0.19, k), *P(ox + 0.04, 0.3, k)], fill=(245, 225, 205, 255))
            ex = 0.5 + sg * 0.14; ey = 0.45                                    # olho
            if blink:
                d.line([*P(ex - 0.06, ey, k), *P(ex + 0.06, ey, k)], fill=(20, 10, 5, 255), width=int(10 * S))
                continue
            d.polygon([P(ex - sg * 0.085, ey - 0.005, k), P(ex - 0.01 * sg, ey - 0.05, k), P(ex + sg * 0.075, ey - 0.02, k), P(ex + sg * 0.06, ey + 0.035, k), P(ex - sg * 0.02, ey + 0.045, k)], fill=(20, 10, 5, 255))
            col = (190, 255, 120, 255) if glow_eyes else (250, 195, 50, 255)
            d.ellipse([*P(ex - 0.05, ey - 0.035, k), *P(ex + 0.05, ey + 0.035, k)], fill=col)
            d.ellipse([*P(ex - 0.013, ey - 0.032, k), *P(ex + 0.013, ey + 0.032, k)], fill=(15, 5, 0, 255))
            d.ellipse([*P(ex + 0.012, ey - 0.026, k), *P(ex + 0.026, ey - 0.012, k)], fill=(255, 255, 255, 255))
        # nariz
        d.polygon([P(0.43, 0.57, k), P(0.57, 0.57, k), P(0.5, 0.65, k)], fill=(205, 115, 115, 255))
        d.ellipse([*P(0.43, 0.555, k), *P(0.57, 0.6, k)], fill=(205, 115, 115, 255))
        d.line([*P(0.5, 0.65, k), *P(0.5, 0.7, k)], fill=(40, 20, 15, 255), width=int(6 * S))
        if snarl > 0.05:
            o = 0.09 * snarl
            d.ellipse([*P(0.38, 0.7 - o * 0.2, k), *P(0.62, 0.74 + o, k)], fill=(70, 15, 25, 255))
            d.ellipse([*P(0.43, 0.73, k), *P(0.57, 0.74 + o * 0.9, k)], fill=(190, 80, 90, 255))
            for sg in (-1, 1):
                fx_ = 0.5 + sg * 0.075
                d.polygon([P(fx_ - 0.018, 0.71, k), P(fx_ + 0.018, 0.71, k), P(fx_, 0.72 + o * 0.85, k)], fill=(250, 248, 240, 255))
        for sg in (-1, 1):
            d.line([*P(0.5, 0.7, k), *P(0.5 + sg * 0.06, 0.74, k), *P(0.5 + sg * 0.12, 0.72, k)], fill=(40, 20, 15, 255), width=int(6 * S))
            for i in range(3):
                for j in range(3): d.ellipse([*P(0.5 + sg * (0.1 + 0.035 * i) - 0.006, 0.64 + 0.03 * j - 0.006, k), *P(0.5 + sg * (0.1 + 0.035 * i) + 0.006, 0.64 + 0.03 * j + 0.006, k)], fill=(70, 40, 30, 255))
    def whiskers(d, k):
        for sg in (-1, 1):
            for j in range(3):
                p0 = (0.5 + sg * 0.17, 0.66 + 0.025 * j); p2 = (0.5 + sg * 0.5, 0.6 + 0.06 * j)
                d.line([P(*q, k) for q in curve(p0, ((p0[0] + p2[0]) / 2, p0[1] - 0.03), p2, 16)], fill=(250, 250, 245, 220), width=int(3 * k * s / 700) + 1)
    m = mk(shape).getchannel("A").filter(ImageFilter.GaussianBlur(s / 90)).point(lambda v: 255 if v > 140 else (0 if v < 100 else (v - 100) * 6))
    out = shade_mask(m, (250, 160, 55), (215, 100, 30), seed=13, tex=0.28)
    wl = _clip(mk(white), m)
    wl = shade_mask(wl.getchannel("A").filter(ImageFilter.GaussianBlur(s / 260)), (255, 252, 245), (225, 215, 205), seed=4, tex=0.12)
    out.alpha_composite(wl)
    out.alpha_composite(_clip(mk(stripes), m))
    out.alpha_composite(_clip(mk(detail), m))
    out.alpha_composite(_edge_dark(m, s / 130))
    out.alpha_composite(mk(whiskers))
    if glow_eyes:
        for sg in (-1, 1):
            g = glow(s * 0.12, (190, 255, 120), 0.7, 1.6); paste_at(out, g, s * (0.5 + sg * 0.14) - g.width / 2, s * 0.45 - g.height / 2)
    if len(_TF) > 60: _TF.clear()
    _TF[key] = out; return out
