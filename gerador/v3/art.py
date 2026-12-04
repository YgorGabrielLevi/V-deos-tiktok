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

# ---------- CHUVA (03/12, "E se a chuva não parasse nunca mais?") ----------
# rain_layer: 3 camadas de pingos com profundidade (perto = longo e borrado, longe = fino), rolando no tempo.
# flood_water: água de enchente em numpy (barrenta, ondulação, reflexo, espuma na linha d'água, anéis dos pingos).
# bueiro_hd + geyser: bueiro na guia devolvendo água. house_hd: casinha com textura e janelas acesas.
# umbrella_hd: guarda-chuva com gomos e luz. rain_gauge: pluviômetro de vidro enchendo. window_rain: vidro com gotas.
# lightning: raio com galhos + clarão.
_RAINTEX = {}
def _rain_tex(layer, ang):
    key = (layer, ang)
    if key in _RAINTEX: return _RAINTEX[key]
    Hh = 1920 * 2; rnd = random.Random(11 + layer)
    lay = Image.new("L", (1080 + 400, Hh), 0); d = ImageDraw.Draw(lay)
    n, L, wd, a = ((520, 46, 2, 120), (300, 80, 3, 170), (90, 150, 6, 210))[layer]
    dx = math.tan(math.radians(ang))
    for i in range(n):
        x = rnd.uniform(0, lay.width); y = rnd.uniform(0, Hh - L); l = L * rnd.uniform(0.7, 1.3)
        d.line([x, y, x + dx * l, y + l], fill=int(a * rnd.uniform(0.6, 1.0)), width=wd)
    lay = lay.filter(ImageFilter.GaussianBlur((0.6, 0.8, 2.2)[layer]))
    _RAINTEX[key] = lay; return lay

def rain_layer(im, T, density=1.0, ang=12, col=(205, 220, 255), speed=1.0, layers=(0, 1, 2)):
    """chuva por cima da cena (3 profundidades). density 0..1.5 controla a opacidade."""
    W_, H_ = im.size
    for L in layers:
        tex = _rain_tex(L, ang); v = (1400, 2300, 3300)[L] * speed
        off = int(T * v) % (tex.height // 2)
        xo = int(math.tan(math.radians(ang)) * T * v) % 200
        a = tex.crop((xo, tex.height // 2 - off, xo + W_, tex.height // 2 - off + H_))
        a = a.point(lambda q, k=density: int(min(255, q * k)))
        lay = Image.new("RGBA", (W_, H_), col + (0,)); lay.putalpha(a)
        im.alpha_composite(lay)

def splashes(im, T, y0, y1, n=40, seed=3, col=(220, 235, 255)):
    """coroinhas de pingo batendo no chão/na água entre y0 e y1."""
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for j in range(n):
        per = rnd.uniform(0.35, 0.7); ph = (T / per + rnd.random()) % 1
        cyc = int(T / per + rnd.random())
        r2 = random.Random(seed * 1000 + j * 31 + cyc)
        x = r2.uniform(0, im.width); y = r2.uniform(y0, y1); s = 0.5 + (y - y0) / max(1, y1 - y0)
        rw = (8 + 34 * ph) * s; rh = rw * 0.3; a = int(200 * (1 - ph))
        d.ellipse([x - rw, y - rh, x + rw, y + rh], outline=col + (a,), width=max(1, int(2 * s)))
        if ph < 0.4:
            for k in (-1, 0, 1):
                hx = x + k * 10 * s * ph * 4; hy = y - 26 * s * math.sin(ph / 0.4 * math.pi)
                d.ellipse([hx - 3 * s, hy - 3 * s, hx + 3 * s, hy + 3 * s], fill=col + (a,))

_FW = fbm(256, 512, 5, 77, base=8)
def flood_water(im, T, level, tint="mud", x0=0, x1=None, rings=True, bob=12):
    """água de enchente do y=level até o fim; superfície ondulando, faixas de reflexo, espuma na borda."""
    W_, H_ = im.size; x1 = W_ if x1 is None else x1
    level = int(level)
    if level >= H_: return
    hh = H_ - level + 40; top = level - 40
    yy, xx = np.mgrid[0:hh, x0:x1].astype(np.float32)
    surf = 40 + bob * np.sin(xx[0] / 90 + T * 2.4) + 6 * np.sin(xx[0] / 31 - T * 3.7)
    depth = yy - surf[None, :]
    persp = np.clip(depth / 700, 0, 1)
    n = _FW[((yy * (0.25 + 0.6 * persp) + T * 18).astype(np.int32)) % 256, ((xx * 0.5 + T * 25 * (1 - persp)).astype(np.int32)) % 512]
    stops = {"mud": [(0, (190, 150, 95)), (0.35, (140, 105, 65)), (1, (60, 45, 35))],
             "sea": [(0, (120, 190, 200)), (0.35, (40, 110, 140)), (1, (10, 35, 60))],
             "night": [(0, (110, 100, 140)), (0.35, (60, 55, 90)), (1, (20, 18, 35))]}[tint]
    col = colormap(persp, stops)
    band = np.sin(yy * (0.09 - 0.05 * persp) + n * 6 - T * 2.0)
    col *= (0.82 + 0.25 * n + 0.08 * band)[..., None]
    glint = np.clip((band - 0.86) * 7, 0, 1) * np.clip(1 - persp * 1.4, 0, 1)
    col = col * (1 - 0.6 * glint[..., None]) + np.array([235, 240, 255]) * 0.6 * glint[..., None]
    foam = np.clip(1 - np.abs(depth) / (7 + 9 * n), 0, 1) * (depth > -4)
    col = col * (1 - foam[..., None]) + np.array([235, 230, 215]) * foam[..., None]
    a = np.clip(depth + 2, 0, 1)
    img = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    im.alpha_composite(img, (x0, top))
    if rings:
        rnd = random.Random(9); d = ImageDraw.Draw(im)
        for j in range(26):
            per = rnd.uniform(0.6, 1.1); ph = (T / per + rnd.random()) % 1
            r2 = random.Random(j * 77 + int(T / per + rnd.random()))
            x = r2.uniform(x0, x1); yrel = r2.uniform(60, hh - 20); y = top + yrel
            s = 0.4 + 1.2 * min(1, yrel / 700)
            rw = (6 + 40 * ph) * s
            d.ellipse([x - rw, y - rw * 0.28, x + rw, y + rw * 0.28], outline=(235, 240, 255, int(150 * (1 - ph))), width=max(1, int(2 * s)))

_BUE = {}
def bueiro_hd(s=1.0):
    """bueiro de guia (boca de lobo) visto de frente: concreto com textura, boca escura e grade de ferro."""
    if s in _BUE: return _BUE[s]
    w, h = int(760 * s), int(330 * s)
    def draw(dd, lay, k):
        S = s * k
        dd.rounded_rectangle([0, 0, w * k, h * k], int(22 * S), fill=(255, 255, 255, 255))
    m = ss(w, h, draw).getchannel("A")
    spr = shade_mask(m, (175, 170, 175), (120, 115, 125), seed=5, tex=0.35)
    d = ImageDraw.Draw(spr)
    d.rounded_rectangle([60 * s, 110 * s, w - 60 * s, h - 60 * s], int(18 * s), fill=(18, 14, 22))
    for j in range(11):
        x = 90 * s + j * (w - 180 * s) / 10
        d.rounded_rectangle([x - 9 * s, 104 * s, x + 9 * s, h - 54 * s], int(6 * s), fill=(70, 62, 70), outline=(30, 25, 30), width=max(1, int(3 * s)))
        d.line([x - 4 * s, 112 * s, x - 4 * s, h - 64 * s], fill=(130, 120, 125), width=max(1, int(3 * s)))
    d.rectangle([0, 0, w, 26 * s], fill=(205, 200, 205))
    spr.alpha_composite(_edge_dark(m, max(3, int(5 * s)), (50, 45, 55)))
    _BUE[s] = spr; return spr

def geyser(im, T, x, y, w=420, hgt=520, strength=1.0, seed=4):
    """água jorrando do bueiro: jatos em arco (tubos que afinam, com miolo claro), spray em parábola e névoa."""
    rnd = random.Random(seed); H_ = hgt * strength
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(13):
        sx = x + (j - 6) * w / 15
        lean = (j - 6) / 6 * w * (0.9 + 0.2 * math.sin(T * 3 + j))
        hh = H_ * (0.6 + 0.4 * abs(math.sin(T * 4 + j * 1.3))) * (1 - 0.35 * abs(j - 6) / 6)
        pts = curve((sx, y), (sx + lean * 0.25, y - hh * 1.5), (sx + lean, y - hh * 0.15), 160)
        tube(d, pts, w / 26, w / 60, (150, 195, 235, 200))
        tube(d, pts[:112], w / 60, w / 120, (235, 245, 255, 230))
    lay = lay.filter(ImageFilter.GaussianBlur(2.5)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    for j in range(120):
        ph = (T * rnd.uniform(0.9, 1.6) + rnd.random()) % 1
        vx = rnd.uniform(-1, 1) * w * 1.1; vy = H_ * rnd.uniform(0.6, 1.3)
        px = x + vx * ph; py = y - vy * 2.2 * ph + vy * 2.2 * ph * ph
        r = rnd.uniform(3, 9) * (1 - 0.5 * ph)
        d.ellipse([px - r, py - r * 1.3, px + r, py + r * 1.3], fill=(225, 240, 255, int(230 * (1 - ph * 0.7))))
    paste_at(im, glow(int(w * 0.7), (220, 235, 255), 0.3, 1.5), x, y - H_ * 0.2)

_BOT = {}
def bottle_hd(s=1.0):
    """garrafa PET de 1 litro (vidro claro, gargalo, tampa, rótulo) — só o casco; a água é desenhada por fora."""
    if s in _BOT: return _BOT[s]
    w, h = int(180 * s), int(470 * s)
    def draw(dd, lay, k):
        S = s * k
        dd.rounded_rectangle([10 * S, 150 * S, 170 * S, 465 * S], int(45 * S), fill=(255, 255, 255, 255))
        dd.polygon([(30 * S, 170 * S), (150 * S, 170 * S), (115 * S, 70 * S), (65 * S, 70 * S)], fill=(255, 255, 255, 255))
        dd.rectangle([65 * S, 40 * S, 115 * S, 80 * S], fill=(255, 255, 255, 255))
    m = ss(w, h, draw).getchannel("A")
    spr = Image.new("RGBA", (w, h), (215, 235, 255, 0)); spr.putalpha(m.point(lambda v: int(v * 0.35)))
    spr.alpha_composite(_edge_dark(m, max(3, int(6 * s)), (235, 245, 255)))
    d = ImageDraw.Draw(spr)
    d.rounded_rectangle([60 * s, 0, 120 * s, 45 * s], int(8 * s), fill=(230, 70, 80))
    d.rectangle([12 * s, 250 * s, 168 * s, 320 * s], fill=(255, 210, 60, 230))
    d.rectangle([30 * s, 170 * s, 44 * s, 440 * s], fill=(255, 255, 255, 120))
    _BOT[s] = spr; return spr

_HOUSE = {}
def house_hd(w=360, h=420, seed=1, night=True, wall=None):
    """casinha: parede com textura, telhado de telha, porta, janelas acesas (silhueta lisa, contorno escuro)."""
    key = (w, h, seed, night, wall)
    if key in _HOUSE: return _HOUSE[key]
    rnd = random.Random(seed)
    roof_h = h * 0.32
    def body(dd, lay, k):
        dd.rectangle([w * 0.06 * k, roof_h * k, w * 0.94 * k, h * k], fill=(255, 255, 255, 255))
    def roof(dd, lay, k):
        dd.polygon([(0, roof_h * k + 4 * k), (w * 0.5 * k, 0), (w * k, roof_h * k + 4 * k)], fill=(255, 255, 255, 255))
    wc = wall or [(235, 200, 150), (200, 220, 230), (240, 170, 160), (210, 230, 180)][seed % 4]
    if night: wc = tuple(int(v * 0.55) for v in wc)
    mb = ss(w, h, body).getchannel("A"); mr = ss(w, h, roof).getchannel("A")
    spr = shade_mask(mb, wc, tuple(int(v * 0.75) for v in wc), seed=seed, tex=0.3)
    rc = (170, 70, 55) if not night else (90, 40, 45)
    r = shade_mask(mr, rc, tuple(int(v * 0.7) for v in rc), seed=seed + 9, tex=0.4)
    dr = ImageDraw.Draw(r)
    for j in range(1, 5):                                              # fiadas de telha
        yj = roof_h * j / 5; half = w * 0.5 * yj / roof_h
        dr.line([w * 0.5 - half, yj, w * 0.5 + half, yj], fill=tuple(int(v * 0.6) for v in rc) + (200,), width=3)
    spr.alpha_composite(r)
    d = ImageDraw.Draw(spr)
    lit = (255, 215, 120) if night else (170, 210, 240)
    for j, wx in enumerate((0.22, 0.62)):
        x0, y0 = w * wx, roof_h + h * 0.12
        on = night and rnd.random() < 0.8
        d.rounded_rectangle([x0, y0, x0 + w * 0.2, y0 + h * 0.2], 6, fill=lit if (on or not night) else (40, 40, 60), outline=(60, 45, 40), width=5)
        d.line([x0 + w * 0.1, y0, x0 + w * 0.1, y0 + h * 0.2], fill=(60, 45, 40), width=4)
    d.rounded_rectangle([w * 0.4, h * 0.66, w * 0.58, h], 8, fill=(110, 65, 45) if not night else (55, 35, 30))
    full = Image.fromarray(np.maximum(np.asarray(mb), np.asarray(mr)))
    spr.alpha_composite(_edge_dark(full, 4, (35, 25, 30)))
    _HOUSE[key] = spr; return spr

_UMB = {}
def umbrella_hd(s=400, col=(230, 60, 90), ang=0):
    """guarda-chuva aberto: gomos com luz e sombra, borda recortada, cabo em J."""
    key = (s, col, ang)
    if key in _UMB: return _UMB[key]
    w, h = s, int(s * 1.05)
    def canopy(dd, lay, k):
        S = k; cx, cy, R = w * S / 2, h * 0.36 * S, w * 0.48 * S
        dd.pieslice([cx - R, cy - R * 0.8, cx + R, cy + R * 0.8], 180, 360, fill=(255, 255, 255, 255))
        for j in range(6):                                              # borda em arcos (gomos)
            x0 = cx - R + j * 2 * R / 6
            dd.ellipse([x0, cy - R * 0.08, x0 + 2 * R / 6, cy + R * 0.12], fill=(255, 255, 255, 255))
    m = ss(w, h, canopy).getchannel("A")
    spr = shade_mask(m, tuple(min(255, int(v * 1.15)) for v in col), tuple(int(v * 0.6) for v in col), seed=3, tex=0.15)
    d = ImageDraw.Draw(spr); cx, cy, R = w / 2, h * 0.36, w * 0.48
    for j in range(1, 6):                                               # costuras dos gomos
        x = cx - R + j * 2 * R / 6
        d.line(curve((cx, cy - R * 0.8), ((cx + x) / 2, cy - R * 0.45), (x, cy + R * 0.03), 20), fill=tuple(int(v * 0.55) for v in col) + (255,), width=max(2, s // 120))
    for j in range(0, 6, 2):                                            # gomos claros alternados
        pass
    hl = Image.new("L", spr.size, 0); ImageDraw.Draw(hl).ellipse([cx - R * 0.7, cy - R * 0.75, cx - R * 0.05, cy - R * 0.25], fill=90)
    hl = hl.filter(ImageFilter.GaussianBlur(s / 25))
    shine = Image.new("RGBA", spr.size, (255, 255, 255, 0)); shine.putalpha(Image.fromarray(np.minimum(np.asarray(hl), np.asarray(m))))
    spr.alpha_composite(shine)
    spr.alpha_composite(_edge_dark(m, max(3, s // 90), tuple(int(v * 0.35) for v in col)))
    def handle(dd, lay, k):
        S = k
        dd.line([cx * S, (cy - R * 0.8) * S, cx * S, h * 0.9 * S], fill=(60, 50, 55, 255), width=int(max(3, s / 45) * S))
        dd.arc([(cx - s * 0.1) * S, (h * 0.82) * S, cx * S + 2, (h * 0.98) * S], 0, 180, fill=(60, 50, 55, 255), width=int(max(3, s / 40) * S))
        dd.ellipse([(cx - s * 0.02) * S, (cy - R * 0.86) * S, (cx + s * 0.02) * S, (cy - R * 0.78) * S], fill=(60, 50, 55, 255))
    hd = ss(w, h, handle); hd.alpha_composite(spr); spr = hd
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    _UMB[key] = spr; return spr

def rain_gauge(im, T, x, yb, hpx, frac, w=150, label_every=None):
    """pluviômetro de vidro: tubo com reflexo, régua de 0 a hpx, água subindo até frac (0..1) com menisco."""
    d = ImageDraw.Draw(im)
    glass = Image.new("RGBA", (w + 40, hpx + 80), (0, 0, 0, 0)); dg = ImageDraw.Draw(glass)
    dg.rounded_rectangle([20, 40, 20 + w, 40 + hpx], 30, fill=(200, 230, 255, 45), outline=(230, 245, 255, 220), width=6)
    dg.polygon([(0, 0), (w + 40, 0), (20 + w - 8, 40), (28, 40)], fill=(200, 230, 255, 120))
    hw = int(hpx * clamp01(frac))
    if hw > 0:
        wat = Image.new("RGBA", (w - 12, hw), (0, 0, 0, 0)); dw = ImageDraw.Draw(wat)
        for yv in range(hw):
            t = yv / max(1, hw); dw.line([0, yv, w - 12, yv], fill=(int(70 + 60 * (1 - t)), int(150 + 50 * (1 - t)), 255, 220))
        glass.alpha_composite(wat, (26, 40 + hpx - hw - 6 if hw < hpx - 6 else 40))
        yy = 40 + hpx - hw - 6
        dg.ellipse([26, yy - 8, 26 + w - 12, yy + 8], fill=(190, 230, 255, 240))
        rnd = random.Random(int(T * 6))
        for j in range(6):                                              # bolhinhas
            bx = 40 + rnd.uniform(0, w - 40); by = yy + 20 + ((T * 160 + j * 97) % max(1, hw - 20))
            dg.ellipse([bx - 5, by - 5, bx + 5, by + 5], outline=(230, 245, 255, 180), width=2)
    dg.rectangle([34, 60, 44, 40 + hpx - 20], fill=(255, 255, 255, 90))      # reflexo
    im.alpha_composite(glass, (int(x - w / 2 - 20), int(yb - hpx - 40)))

def clamp01(v): return max(0.0, min(1.0, v))

def window_rain(w, h, T, seed=2):
    """vidro molhado: gotas paradas + gotas escorrendo com rastro, com brilho (camada RGBA w x h)."""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rnd = random.Random(seed)
    for j in range(90):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(3, 9)
        d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=(220, 235, 255, 70)); d.ellipse([x - r * 0.4, y - r * 0.7, x, y - r * 0.2], fill=(255, 255, 255, 160))
    for j in range(14):
        x = rnd.uniform(10, w - 10); sp = rnd.uniform(120, 320); y0 = rnd.uniform(-h, h)
        y = (y0 + T * sp) % (h + 200) - 100; r = rnd.uniform(7, 13)
        d.line([x, y - rnd.uniform(80, 260), x + 3 * math.sin(y / 30), y], fill=(210, 230, 255, 70), width=int(r * 0.8))
        d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=(225, 240, 255, 150)); d.ellipse([x - r * 0.45, y - r * 0.8, x, y - r * 0.2], fill=(255, 255, 255, 230))
    return lay

def lightning(im, T, t_flash, x, y0=0, y1=900, seed=1, dur=0.35):
    """raio com galhos e clarão; aparece em t_flash e some em dur s."""
    k = T - t_flash
    if not (0 <= k <= dur): return 0.0
    a = (1 - k / dur) ** 1.5 * (0.6 + 0.4 * (int(k * 30) % 2))
    im.alpha_composite(Image.new("RGBA", im.size, (220, 210, 255, int(110 * a))))
    rnd = random.Random(seed); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def bolt(xa, ya, yb, wd, depth):
        px, py = xa, ya
        while py < yb:
            nx, ny = px + rnd.uniform(-60, 60), py + rnd.uniform(40, 90)
            d.line([px, py, nx, ny], fill=(250, 245, 255, int(255 * a)), width=wd)
            if depth < 2 and rnd.random() < 0.18: bolt(nx, ny, ny + rnd.uniform(120, 300), max(2, wd // 2), depth + 1)
            px, py = nx, ny
    bolt(x, y0, y1, 9, 0)
    glow_l = lay.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(glow_l); im.alpha_composite(glow_l); im.alpha_composite(lay)
    return a

# ---------- AVIÃO (04/12, pedido do @itsareprime) ----------
_AP = {}
def airliner_hd(w=800, flip=False, lights=False):
    """jato comercial de lado (nariz para a direita), com faixa nas cores do canal, janelas e turbina.
    lights=True liga as luzes de navegação (cena noturna)."""
    key = (int(w), flip, lights)
    if key in _AP: return _AP[key]
    CW, CH = 1000, 380; h = int(w * CH / CW); K = 3
    def mk(fn):
        lay = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), w * K / CW)
        return lay.resize((w, h), Image.LANCZOS)
    F = (255, 255, 255, 255)
    def body(d, S):
        P = lambda x, y: (x * S, y * S)
        d.rounded_rectangle([*P(90, 150), *P(860, 250)], int(50 * S), fill=F)            # fuselagem
        d.rectangle([*P(400, 150), *P(880, 250)], fill=F)
        d.pieslice([*P(780, 150), *P(990, 250)], 270, 90, fill=F)                          # nariz
        d.polygon([P(90, 200), P(150, 150), P(60, 40), P(20, 40), P(60, 200)], fill=F)      # leme
    def far(d, S):
        P = lambda x, y: (x * S, y * S)
        d.polygon([P(420, 190), P(560, 190), P(430, 110), P(390, 110)], fill=F)            # asa de trás
        d.polygon([P(120, 175), P(190, 175), P(120, 130), P(100, 130)], fill=F)            # estabilizador de trás
    def near(d, S):
        P = lambda x, y: (x * S, y * S)
        d.polygon([P(400, 215), P(580, 215), P(420, 345), P(360, 345)], fill=F)            # asa da frente
        d.rounded_rectangle([*P(440, 250), *P(580, 300)], int(24 * S), fill=F)              # turbina
        d.polygon([P(110, 215), P(200, 215), P(120, 270), P(90, 270)], fill=F)             # estabilizador
    def detail(d, S):
        P = lambda x, y: (x * S, y * S)
        d.rounded_rectangle([*P(100, 210), *P(930, 226)], int(8 * S), fill=(110, 50, 190, 255))   # faixa roxa
        d.rounded_rectangle([*P(100, 228), *P(900, 236)], int(4 * S), fill=(255, 210, 40, 255))   # faixa amarela
        for i in range(24):
            x = 230 + i * 26; d.rounded_rectangle([*P(x, 172), *P(x + 12, 188)], int(5 * S), fill=(40, 60, 90, 255))
        d.polygon([P(918, 170), P(958, 178), P(966, 192), P(915, 190)], fill=(40, 60, 90, 255))  # cabine
        d.polygon([P(30, 50), P(70, 50), P(120, 150), P(90, 150)], fill=(110, 50, 190, 255))    # leme roxo
        d.ellipse([*P(565, 255), *P(590, 295)], fill=(40, 40, 50, 255))                          # boca da turbina
    fm = mk(far).getchannel("A"); bm = mk(body).getchannel("A"); nm = mk(near).getchannel("A")
    out = shade_mask(fm, (170, 175, 190), (120, 125, 140), seed=2, tex=0.1)
    out.alpha_composite(_edge_dark(fm, w / 300, (40, 40, 60)))
    bl = shade_mask(bm, (252, 252, 255), (190, 195, 210), seed=3, tex=0.08)
    bl.alpha_composite(_clip(mk(detail), bm))
    bl.alpha_composite(_edge_dark(bm, w / 260, (40, 40, 60)))
    out.alpha_composite(bl)
    nl = shade_mask(nm, (225, 228, 238), (160, 165, 180), seed=4, tex=0.08)
    nd = mk(detail); nl.alpha_composite(_clip(nd, nm))
    nl.alpha_composite(_edge_dark(nm, w / 260, (40, 40, 60)))
    out.alpha_composite(nl)
    if lights:
        for (x, y, c) in ((365, 340, (255, 60, 60)), (50, 40, (255, 255, 255)), (500, 150, (255, 60, 60))):
            g = glow(w * 0.03, c, 0.9, 1.5); paste_at(out, g, x * w / CW - g.width / 2, y * w / CW - g.height / 2)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    if len(_AP) > 60: _AP.clear()
    _AP[key] = out; return out

def contrail(im, x0, y0, x1, y1, alpha=1.0, width=14, T=0.0):
    """trilha branca de condensação (afina e se espalha para trás)."""
    n = 40; lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        t = i / (n - 1); x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + 6 * math.sin(t * 9 + T)
        r = width * (0.4 + 1.6 * t); a = int(200 * alpha * (1 - t) ** 0.7)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(255, 255, 255, a))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
