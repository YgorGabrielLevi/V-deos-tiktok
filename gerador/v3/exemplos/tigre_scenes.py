# "E se você tivesse um TIGRE em casa?" — 02/12 — pedido do @Dennisrj0 — abertura "você ganha..." + história contínua com loop
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *
from sidekick import bit
from art import tiger_hd, tiger_face, glow, paste_at, ss, tube, curve, shade_mask, _edge_dark, rock_hd

def r10(v): return int(round(v / 10) * 10)
def pose(im, expr, x, y, size, T, **k): mascot_pose(im, expr, x, y, r10(size), T, **k)
def bpose(im, expr, x, y, size, T, **k): bit_pose(im, expr, x, y, r10(size), T, **k)
def txt(im, s, x, y, sz, col=(255, 255, 255), stroke=9):
    ImageDraw.Draw(im).text((x, y), s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(10, 5, 20))
def tig(im, x, y, w, T, cub=False, pose_="stand", flip=False, rot=0.0, alpha=1.0):
    """tigre de perfil com o centro em (x, y); pisca sozinho."""
    blink = ((T + x * 0.003) % 3.1) < 0.12
    spr = tiger_hd(r10(w), cub, pose_, flip, blink, T)
    if abs(rot) > 0.5: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_c(im, spr, x, y, alpha)
def face(im, x, y, s, T, snarl=0.0, glow_eyes=False, alpha=1.0):
    blink = (T % 3.4) < 0.1
    paste_c(im, tiger_face(r10(s), round(snarl, 1), glow_eyes, blink), x, y, alpha)

_RAD = {}
def rad(r, col, s=0.8, p=1.6):
    k = (int(r / 4) * 4, col, s, p)
    if k not in _RAD: _RAD[k] = radial(k[0], col, s, p)
    return _RAD[k]
_SKY = {}
def sky(top, bot):
    k = (top, bot)
    if k not in _SKY: _SKY[k] = Image.fromarray(make_bg(top, bot)).convert("RGBA")
    return _SKY[k]

# ---------- cenários (em cache) ----------
_SOFA = {}
def sofa_spr(night=False):
    if night in _SOFA: return _SOFA[night]
    def sofa(dd, lay, k):
        S = k
        dd.rounded_rectangle([0, 60 * S, 620 * S, 330 * S], int(60 * S), fill=(255, 255, 255, 255))
        dd.rounded_rectangle([-10 * S, 160 * S, 110 * S, 400 * S], int(50 * S), fill=(255, 255, 255, 255))
        dd.rounded_rectangle([510 * S, 160 * S, 630 * S, 400 * S], int(50 * S), fill=(255, 255, 255, 255))
        dd.rounded_rectangle([60 * S, 230 * S, 560 * S, 380 * S], int(30 * S), fill=(255, 255, 255, 255))
    m = ss(640, 420, sofa).getchannel("A")
    sof = shade_mask(m, (70, 120, 150), (40, 75, 100), seed=6, tex=0.2) if not night else shade_mask(m, (30, 45, 70), (20, 28, 45), seed=6, tex=0.2)
    sof.alpha_composite(_edge_dark(m, 4, (20, 25, 35)))
    _SOFA[night] = sof; return sof

_ROOM = {}
def room(night=False):
    """sala: parede com papel listrado e textura, rodapé, piso de madeira em perspectiva, janela e sofá."""
    if night in _ROOM: return _ROOM[night]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = fbm(H // 4, W // 4, 5, 21, base=6); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    floor_y = 1240
    wall = colormap(np.clip(yy / floor_y, 0, 1), [(0, (120, 70, 95)), (1, (200, 130, 120))]) if not night else \
        colormap(np.clip(yy / floor_y, 0, 1), [(0, (25, 20, 45)), (1, (60, 40, 70))])
    wall *= (0.92 + 0.1 * n + 0.05 * (np.sin(xx / 22) > 0.6))[..., None]
    t = np.clip((yy - floor_y) / (H - floor_y), 0, 1)
    u = (xx - 540) / (0.35 + 0.65 * t + 1e-3)                                  # tábuas convergindo
    plank = (np.abs(((u / 150) % 1) - 0.5) > 0.47)
    wood = colormap(n, [(0, (110, 62, 38)), (1, (165, 100, 60))]) if not night else colormap(n, [(0, (40, 25, 25)), (1, (70, 45, 40))])
    wood *= (0.75 + 0.35 * t)[..., None]; wood *= (1 - 0.35 * plank)[..., None]
    col = np.where((yy < floor_y)[..., None], wall, wood)
    base = (yy > floor_y - 40) & (yy < floor_y)
    col[base] = (240, 230, 220) if not night else (70, 60, 80)
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([640, 300, 960, 760], 18, fill=(250, 245, 235))                   # janela
    d.rectangle([665, 325, 935, 735], fill=(150, 200, 240) if not night else (20, 25, 60))
    if night:
        d.ellipse([820, 380, 880, 440], fill=(240, 240, 220))
    d.line([800, 325, 800, 735], fill=(250, 245, 235), width=14); d.line([665, 530, 935, 530], fill=(250, 245, 235), width=14)
    img.alpha_composite(sofa_spr(night), (60, floor_y - 330))
    _ROOM[night] = img; return img

_CASA = {}
def casa(im, night=False, dark=0):
    """a sala desfocada (fundo dos planos OBJETO, no lugar do espaço)."""
    key = (night, dark)
    if key not in _CASA:
        b = room(night).filter(ImageFilter.GaussianBlur(14))
        b.alpha_composite(Image.new("RGBA", b.size, (45, 15, 80, dark)))
        _CASA[key] = b
    im.alpha_composite(_CASA[key])

_FOREST = {}
def forest_layers(gold=True):
    """floresta em camadas (céu, morros com textura, árvores de copa redonda, chão) — fundo estático em cache."""
    if gold in _FOREST: return _FOREST[gold]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sk = colormap(np.clip(yy / 1100, 0, 1), [(0, (255, 160, 90)), (0.6, (255, 205, 140)), (1, (255, 235, 180))]) if gold else \
         colormap(np.clip(yy / 1100, 0, 1), [(0, (8, 14, 30)), (1, (25, 45, 60))])
    img = Image.fromarray(np.clip(sk, 0, 255).astype(np.uint8)).convert("RGBA")
    if gold: paste_c(img, radial(420, (255, 245, 210), 0.95, 1.4), 760, 700)
    else: ImageDraw.Draw(img).ellipse([760, 280, 860, 380], fill=(235, 240, 225))
    n = fbm(64, 1080, 4, 7, base=8)
    for j, (base, amp, c1, c2) in enumerate(((880, 120, (205, 120, 90), (170, 95, 80)), (1000, 90, (150, 95, 60), (120, 75, 50)), (1120, 70, (95, 80, 40), (70, 60, 30)))):
        if not gold: c1, c2 = tuple(int(v * 0.22) for v in c1), tuple(int(v * 0.25) for v in c2)
        prof = base - amp * (0.5 + 0.5 * np.sin(xx[0] / (260 - 60 * j) + j * 2)) - 40 * n[j * 10, :]
        m = (yy > prof[None, :]).astype(np.float32)
        tex = fbm(H // 4, W // 4, 4, 20 + j, base=6); tex = np.asarray(Image.fromarray((tex * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        col = np.array(c1, np.float32) * (1 - np.clip((yy - prof[None, :]) / 500, 0, 1))[..., None] + np.array(c2, np.float32) * np.clip((yy - prof[None, :]) / 500, 0, 1)[..., None]
        col *= (0.85 + 0.3 * tex)[..., None]
        lay = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(1.2))
        img.alpha_composite(lay)
        if j < 2:                                                          # árvores de copa redonda nesse morro
            rnd = random.Random(40 + j)
            def trees(d, L, k, rnd=rnd, base=base, j=j):
                for i in range(9 - 2 * j):
                    x = rnd.uniform(0, W) * k; hh = rnd.uniform(160, 300) * k * (1 + 0.5 * j); y = (base - amp * 0.4) * k
                    d.rectangle([x - 8 * k, y - hh * 0.6, x + 8 * k, y + 20 * k], fill=(255, 255, 255, 255))
                    for q in range(6):
                        cx, cy, r = x + rnd.uniform(-60, 60) * k, y - hh * 0.6 - rnd.uniform(0, hh * 0.45), rnd.uniform(45, 85) * k * (1 + 0.4 * j)
                        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
            tm = ss(W, H, trees, 1).getchannel("A")
            tc = (150, 110, 60) if j == 0 else (90, 85, 40)
            if not gold: tc = tuple(int(v * 0.22) for v in tc)
            img.alpha_composite(shade_mask(tm, tuple(min(255, int(v * 1.15)) for v in tc), tuple(int(v * 0.7) for v in tc), seed=30 + j, tex=0.35))
    _FOREST[gold] = img; return img

def forest(im, T, gold=True):
    im.alpha_composite(forest_layers(gold))
    if gold:
        rnd = random.Random(5); d = ImageDraw.Draw(im)
        for j in range(18):                                                # poeira dourada no ar
            x = (rnd.uniform(0, W) + T * 20) % W; y = rnd.uniform(500, 1300) + 15 * math.sin(T + j)
            paste_c(im, rad(14, (255, 240, 200), 0.6, 1.5), x, y)

_GRASS = {}
def grass(seed, col_top, col_bot, h=700, dens=150):
    """faixa de capim alto (lâminas curvas, desenhadas em 3x)."""
    key = (seed, col_top, h)
    if key in _GRASS: return _GRASS[key]
    rnd = random.Random(seed)
    def draw(d, lay, k):
        for i in range(dens):
            x = rnd.uniform(-40, W + 40) * k; hh = rnd.uniform(0.45, 1.0) * h * k; bend = rnd.uniform(-90, 90) * k
            t = rnd.random(); c = tuple(int(col_bot[j] + (col_top[j] - col_bot[j]) * t) for j in range(3))
            tube(d, curve((x, h * k), (x + bend * 0.3, h * k - hh * 0.6), (x + bend, h * k - hh), 30), 9 * k, 1 * k, c + (255,))
    spr = ss(W + 80, h, draw, 2); _GRASS[key] = spr; return spr

def jungle(im, T, gold=True):
    im.alpha_composite(sky((255, 170, 90), (255, 225, 150)) if gold else sky((5, 10, 20), (20, 40, 35)))
    if gold: paste_c(im, rad(380, (255, 240, 190), 0.9, 1.4), 760, 620)
    for j, (yb, c1, c2, sp) in enumerate(((1050, (120, 110, 60), (90, 80, 40), 10), (1250, (170, 140, 60), (110, 90, 40), 25))):
        if not gold: c1, c2 = tuple(v // 4 for v in c1), tuple(v // 4 for v in c2)
        g = grass(30 + j, c1, c2, 600, 140)
        im.alpha_composite(g, (int(-40 + (T * sp) % 40), yb - 600 + 100 * j))

# ---------- objetos ----------
_STEAK = {}
def steak(s=200, seed=1):
    key = (s, seed)
    if key in _STEAK: return _STEAK[key]
    rnd = random.Random(seed)
    def draw(d, lay, k):
        pts = []
        for i in range(14):
            a = i / 14 * 2 * math.pi; r = s * k * 0.42 * (1 + 0.12 * math.sin(3 * a + seed)) * rnd.uniform(0.95, 1.05)
            pts.append((s * k / 2 + r * math.cos(a), s * k * 0.36 + r * 0.6 * math.sin(a)))
        d.polygon(pts, fill=(255, 255, 255, 255))
    m = ss(s, int(s * 0.72), draw).getchannel("A").filter(ImageFilter.GaussianBlur(s / 60))
    spr = shade_mask(m, (205, 70, 70), (150, 40, 45), seed=seed, tex=0.45)
    d = ImageDraw.Draw(spr)
    for j in range(4):                                                 # gordura marmorizada
        y = s * (0.2 + 0.1 * j); d.arc([s * 0.2, y - s * 0.1, s * 0.8, y + s * 0.1], 200, 340, fill=(250, 220, 215, 200), width=max(2, s // 40))
    spr.alpha_composite(_edge_dark(m, max(3, s // 45), (90, 20, 25)))
    _STEAK[key] = spr; return spr

def scale_plate(im, x, y, w, value, T, t0, unit="kg", col=(70, 255, 140)):
    """balança de chão com visor digital contando."""
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - w / 2, y, x + w / 2, y + 90], 30, fill=(225, 230, 240), outline=(120, 125, 140), width=6)
    d.rounded_rectangle([x - 110, y + 18, x + 110, y + 72], 12, fill=(20, 30, 25))
    v = value * ease_out(clamp((T - t0) / 1.0))
    s = (br(v, 1) if value < 5 else br(v)) + " " + unit
    d.text((x, y + 46), s, font=font(46), fill=col, anchor="mm")

def calendar(im, T, t0, top, big, x=540, y=780, col=(220, 60, 60)):
    e = ease_out_back(clamp((T - t0) / 0.45))
    lay = Image.new("RGBA", (720, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 719, 639], 40, fill=(250, 250, 245))
    d.rounded_rectangle([0, 0, 719, 170], 40, fill=col); d.rectangle([0, 120, 719, 170], fill=col)
    d.text((360, 90), top, font=font(84), fill=(255, 255, 255), anchor="mm")
    d.text((360, 410), big, font=font(250), fill=(30, 20, 40), anchor="mm")
    for j in range(5):                                                   # folhas voando
        ph = ((T - t0) * 2.2 + j / 5) % 1
        if False:
            pg = Image.new("RGBA", (300, 200), (245, 245, 240, int(230 * (1 - ph))))
            paste_c(im, pg.rotate(40 * ph * (1 if j % 2 else -1), expand=True), x + (j - 2) * 120 + 300 * ph * (1 if j % 2 else -1), y - 300 - 500 * ph)
    paste_c(im, lay.rotate(3 * math.sin(T * 1.5), resample=Image.BICUBIC, expand=True), x, y, clamp((T - t0) * 4), max(0.05, e))

def claw_marks(im, T, t0, x, y, s=1.0):
    d = ImageDraw.Draw(im)
    for j in range(3):
        k = ease_out(clamp((T - t0 - 0.08 * j) / 0.25))
        if k <= 0: continue
        x0, y0 = x + (j - 1) * 110 * s - 120 * s, y - 260 * s
        x1, y1 = x0 + 240 * s * k, y0 + 520 * s * k
        pts = curve((x0, y0), ((x0 + x1) / 2 + 30 * s, (y0 + y1) / 2), (x1, y1), 40)
        def strip(ps, r0, r1, off=0):
            L, R_ = [], []
            for i, (px, py) in enumerate(ps):
                j2 = min(i + 1, len(ps) - 1); j1 = max(i - 1, 0)
                tx, ty = ps[j2][0] - ps[j1][0], ps[j2][1] - ps[j1][1]; nn = math.hypot(tx, ty) or 1
                r = r0 + (r1 - r0) * i / (len(ps) - 1); r *= math.sin(math.pi * (0.15 + 0.85 * i / (len(ps) - 1))) ** 0.5
                L.append((px - ty / nn * r + off, py + tx / nn * r)); R_.append((px + ty / nn * r + off, py - tx / nn * r))
            return L + R_[::-1]
        d.polygon(strip(pts, 26 * s, 6 * s), fill=(60, 25, 30, 255))
        d.polygon(strip(pts, 9 * s, 2 * s, 8 * s), fill=(240, 200, 190, 150))

def gift_box(im, x, y, s, open_k, T, peek=0.0, inside=None):
    """caixa de presente; open_k 0..1 levanta a tampa; peek mostra os olhos do filhote na fresta;
    inside(im) desenha o que está DENTRO da caixa (fica atrás da frente da caixa)."""
    if inside is not None:
        d0 = ImageDraw.Draw(im); d0.rectangle([x - 140 * s, y - 40 * s, x + 140 * s, y + 10 * s], fill=(70, 15, 30))
        inside(im)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 150 * s, y - 40 * s, x + 150 * s, y + 200 * s], int(16 * s), fill=(200, 50, 70), outline=(120, 20, 40), width=int(6 * s))
    d.rectangle([x - 26 * s, y - 40 * s, x + 26 * s, y + 200 * s], fill=(255, 210, 60))
    if peek > 0:                                                         # olhos acesos espiando pela fresta
        d.rectangle([x - 140 * s, y - 40 * s - 70 * s * peek, x + 140 * s, y - 40 * s], fill=(15, 5, 10))
        for sg in (-1, 1):
            gx, gy = x + sg * 50 * s, y - 40 * s - 30 * s * peek
            paste_c(im, rad(int(70 * s), (255, 210, 80), 0.9 * peek, 1.5), gx, gy)
            d.ellipse([gx - 24 * s, gy - 15 * s, gx + 24 * s, gy + 15 * s], fill=(255, 210, 70, int(255 * peek)))
            d.ellipse([gx - 6 * s, gy - 14 * s, gx + 6 * s, gy + 14 * s], fill=(20, 10, 5, int(255 * peek)))
        open_k = max(open_k, 0.0)
    ly = y - 40 * s - 160 * s * open_k - 95 * s * peek; la = -30 * open_k - 8 * peek
    lid = Image.new("RGBA", (int(340 * s), int(70 * s)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lid)
    dl.rounded_rectangle([0, 0, lid.width - 1, lid.height - 1], int(14 * s), fill=(225, 65, 85), outline=(120, 20, 40), width=int(6 * s))
    dl.rectangle([lid.width / 2 - 26 * s, 0, lid.width / 2 + 26 * s, lid.height], fill=(255, 210, 60))
    dl.ellipse([lid.width / 2 - 60 * s, -10 * s, lid.width / 2, 30 * s], outline=(255, 210, 60), width=int(10 * s))
    dl.ellipse([lid.width / 2, -10 * s, lid.width / 2 + 60 * s, 30 * s], outline=(255, 210, 60), width=int(10 * s))
    paste_c(im, lid.rotate(la, resample=Image.BICUBIC, expand=True), x + 120 * s * open_k, ly)

# ---------- CAPA / ABERTURA: você ganha o filhote... e a sombra do tigre adulto na parede ----------
def cena(im, T=0.4, k=1.0):
    im.alpha_composite(room(night=True))
    sh = tiger_hd(1300, False, "crouch", True)                         # sombra do adulto (o futuro)
    a = sh.getchannel("A").point(lambda v: int(v * 0.75 * k))
    shadow = Image.new("RGBA", sh.size, (10, 5, 15, 255)); shadow.putalpha(a)
    paste_c(im, shadow.filter(ImageFilter.GaussianBlur(6)), 520, 720, 1, 0.85 + 0.15 * k)
    for sg in (-1, 1):                                                 # olhos acesos na sombra
        pass
    ex, ey = 520 - 1300 * 0.85 * 0.36 * (0.85 + 0.15 * k) / 0.85, 720 - 130
    paste_c(im, rad(60, (190, 255, 120), 0.9 * k, 1.5), 210, 560)
    ImageDraw.Draw(im).ellipse([196, 552, 226, 568], fill=(200, 255, 140, int(255 * k)))
    paste_c(im, rad(520, (255, 190, 110), 0.35, 1.6), 540, 1180)       # luz quente no presente
    im.alpha_composite(Image.new("RGBA", im.size, (70, 20, 120, 60)))
    gift_box(im, 760, 1330, 1.15, 1.0, T, inside=lambda m: tig(m, 750, 1225, 470, T, cub=True, flip=True))
    pose(im, "choque", 300, 1300, 560, T, rot=-6, shake=0, breathe=False)
    bpose(im, "alerta", 880, 860, 230, T, rot=8)

# ---------- planos ----------
def abre_presente(im, T, t0):                # ABERTO: o filhote sai da caixa; a sombra do adulto cresce na parede
    k = ease(clamp((T - t0) / 4.0))
    im.alpha_composite(room(night=True))
    sh = tiger_hd(1300, False, "crouch", True)
    shadow = Image.new("RGBA", sh.size, (10, 5, 15, 255)); shadow.putalpha(sh.getchannel("A").point(lambda v: int(v * (0.55 + 0.4 * k))))
    paste_c(im, shadow.filter(ImageFilter.GaussianBlur(6)), 520, 720, 1, 0.7 + 0.3 * k)
    if k > 0.4:
        e = clamp((k - 0.4) * 3)
        paste_c(im, rad(60, (190, 255, 120), 0.9 * e, 1.5), 260 - 50 * k, 590 - 30 * k)
    paste_c(im, rad(520, (255, 190, 110), 0.35, 1.6), 540, 1180)
    op = ease_out_back(clamp((T - t0 - 0.2) / 0.6))
    pk = ease_out_back(clamp((T - t0 - 0.5) / 0.5))
    gift_box(im, 760, 1250, 1.0, op, T, inside=lambda m: tig(m, 760, 1330 - 140 * pk, 380, T, cub=True, flip=True) if pk > 0 else None)
    pose(im, "feliz" if T - t0 < 1.4 else "curioso", 330, 1230, 460, T, rot=-6)

def objeto_1kg(im, T, t0):                   # OBJETO: o filhote na balança de cozinha: 1 kg
    im.alpha_composite(sky((60, 40, 90), (150, 90, 130)))
    paste_c(im, rad(420, (255, 220, 160), 0.35, 1.5), 540, 900)
    d = ImageDraw.Draw(im)
    d.ellipse([190, 1060, 890, 1170], fill=(200, 205, 215), outline=(110, 115, 130), width=6)
    scale_plate(im, 540, 1160, 600, 1.0, T, t0)
    tig(im, 540, 870, 620, T, cub=True)
    counter(im, T, t0 + 0.1, 1, br, 540, 420, 200, 0.5, suffix=" QUILO")

def close_mao(im, T, t0):                    # CLOSE: cabe na sua mão
    im.alpha_composite(room(night=False))
    im.alpha_composite(Image.new("RGBA", im.size, (40, 20, 40, 90)))
    pose(im, "feliz", 540, 1250, 1350, T)
    tig(im, 890, 930 - 10 * abs(math.sin(T * 3)), 330, T, cub=True, flip=True)
    for j in range(4): sparkle(im, 230 + j * 200, 560 + 50 * math.sin(T * 2 + j), T, j)

def pedido_dennis(im, T, t0):                # O Bit apresenta o pedido, com o print do comentário
    casa(im, night=False, dark=60)
    bpose(im, "feliz", 800, 1200, 360, T, rot=-6)
    tig(im, 330 + 40 * math.sin(T * 2), 1260, 330, T, cub=True)
    d = ImageDraw.Draw(im); bx = 470 + 60 * math.sin(T * 2.4)                  # novelo
    d.ellipse([bx - 40, 1300, bx + 40, 1380], fill=(230, 80, 110), outline=(150, 40, 70), width=5)
    comentario(im, T, t0 + 0.15, "print_comentario.png", dur=SC[2] - t0 - 0.5, width=860, y=700)
    pedido(im, T, t0, "@Dennisrj0", dur=SC[2] - t0 - 0.2, y=330)

def objeto_6meses(im, T, t0):                # OBJETO: 6 MESES DEPOIS
    casa(im, night=False, dark=70)
    calendar(im, T, t0, "MESES", "6", col=(240, 120, 40))
    txt(im, "DEPOIS", 540, 1210, 110, HL)

def aberto_30kg(im, T, t0):                  # ABERTO: o tigre jovem na balança: 30 kg
    im.alpha_composite(room(night=False))
    scale_plate(im, 560, 1280, 620, 30, T, t0 - 0.1)
    tig(im, 560, 1050, 640, T)
    pose(im, "nervoso", 170, 1180, 280, T, shake=2)
    counter(im, T, t0, 30, br, 540, 420, 190, 0.7, suffix=" kg")

def objeto_carne(im, T, t0):                 # OBJETO: 7 kg de carne por dia (bifes caindo)
    im.alpha_composite(sky((40, 15, 20), (120, 40, 40)))
    paste_c(im, rad(460, (255, 120, 90), 0.3, 1.5), 540, 1050)
    for j in range(7):
        tj = t0 + 0.12 * j; k = ease_out_back(clamp((T - tj) / 0.35))
        if T < tj: continue
        x = 540 + (j % 3 - 1) * 200 + (j // 3) * 40; y = 1250 - (j // 3) * 120
        yy = y - 700 * (1 - clamp((T - tj) / 0.3))
        paste_c(im, steak(260, j).rotate(10 * (j - 3), resample=Image.BICUBIC, expand=True), x, yy)
    counter(im, T, t0, 7, br, 540, 440, 200, 0.7, suffix=" kg")
    kk = clamp((T - t0 - 0.4) / 0.3)
    if kk > 0: pill(im, "de carne, todo dia", 540, 620, "r", kk, 50)

def aberto_sofa(im, T, t0):                  # ABERTO: a brincadeira vira estrago (pulo no sofá, espuma voando)
    im.alpha_composite(room(night=False))
    k = ease(clamp((T - t0) / 0.9))
    x = lerp(100, 520, k); y = 1020 - 260 * math.sin(math.pi * clamp((T - t0) / 0.9))
    tig(im, x, y, 600, T, pose_="pounce", rot=12 - 20 * k)
    if T - t0 > 0.8:
        rnd = random.Random(3); d = ImageDraw.Draw(im)
        for j in range(26):
            ph = clamp((T - t0 - 0.8) / 1.2); a = rnd.uniform(0, 6.28); v = rnd.uniform(200, 520)
            px, py = 420 + math.cos(a) * v * ph, 1050 + math.sin(a) * v * ph - 300 * ph + 500 * ph * ph
            r = rnd.uniform(8, 18); d.ellipse([px - r, py - r, px + r, py + r], fill=(250, 240, 210, int(255 * (1 - ph * 0.6))))
    pose(im, "choque", 880, 1220, 300, T, shake=4)

def close_marcas(im, T, t0):                 # CLOSE: as marcas de garra na parede (e no braço do sofá)
    im.alpha_composite(room(night=False).crop((90, 160, 990, 1760)).resize((W, H), Image.LANCZOS))
    claw_marks(im, T, t0 + 0.05, 560, 700, 1.3)
    pose(im, "choque", 540, 1400, 900, T, shake=5)

def bit_emboscada(im, T, t0):                # BIT: predador de emboscada — escondido atrás do sofá, à noite
    im.alpha_composite(room(night=True))
    im.alpha_composite(Image.new("RGBA", im.size, (20, 5, 40, 90)))
    k = clamp((T - t0 - 0.4) / 0.6)
    tx = 470 - 40 * k                                                    # o tigre agachado atrás do sofá (só orelhas, olhos e rabo)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    tig(lay, tx, 1010 - 90 * k, 900, T, pose_="crouch")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.85)))
    lay.alpha_composite(Image.new("RGBA", im.size, (15, 5, 30, 0)))
    im.alpha_composite(lay)
    im.alpha_composite(Image.new("RGBA", im.size, (20, 5, 40, 70)))
    sf = sofa_spr(True).copy(); sf.alpha_composite(Image.new("RGBA", sf.size, (20, 5, 40, 0)))
    im.alpha_composite(sf, (60, 1240 - 330))                              # o sofá na frente do tigre
    paste_c(im, rad(50, (255, 220, 120), 0.7 * k, 1.5), tx + 286, 1010 - 90 * k - 15)   # brilho no olho
    pose(im, "curioso", 860, 1380, 260, T)
    explica(im, T, t0 + 0.1, "PREDADOR DE EMBOSCADA", "fica escondido, espera e ataca de surpresa", x=300, y=560, size=300, dur=wt(3, "pula") - t0 - 0.3)

def aberto_pulo(im, T, t0):                  # ABERTO: o bote atravessando a sala
    im.alpha_composite(room(night=True))
    im.alpha_composite(Image.new("RGBA", im.size, (20, 5, 40, 60)))
    k = clamp((T - t0) / 1.0)
    tig(im, lerp(-250, 1250, k), 980 - 320 * math.sin(math.pi * k), 820, T, pose_="pounce", rot=15 - 30 * k)

def close_voce(im, T, t0):                   # CLOSE: "tipo você" — olhos acesos no corredor atrás de você
    im.alpha_composite(room(night=True))
    im.alpha_composite(Image.new("RGBA", im.size, (5, 0, 15, 140)))
    k = clamp((T - t0) / 0.5)
    for sg in (-1, 1):
        x, y = 820 + sg * 50, 620
        paste_c(im, rad(60, (190, 255, 120), 0.8 * k, 1.5), x, y)
        ImageDraw.Draw(im).ellipse([x - 18, y - 10, x + 18, y + 10], fill=(210, 255, 150, int(255 * k)))
    pose(im, "nervoso", 430, 1330, 1150, T, shake=3)

def objeto_2anos(im, T, t0):                 # OBJETO: 2 ANOS
    casa(im, night=True, dark=40)
    calendar(im, T, t0, "ANOS", "2", col=(200, 40, 50))

def aberto_150(im, T, t0):                   # ABERTO: o tigre adulto ocupa a sala; você do tamanho do sofá
    im.alpha_composite(room(night=False))
    z = 1 + 0.06 * clamp((T - t0) / 3)
    tig(im, 520, 1010, int(1150 * z), T)
    pose(im, "choque", 900, 1300, 220, T, shake=3)
    counter(im, T, t0 + 0.05, 150, br, 540, 380, 200, 0.9, suffix=" kg")
    kk = clamp((T - wt(4, "quilos")) / 0.3)
    if kk > 0: pill(im, "= 2 pessoas adultas", 540, 560, "w", kk, 50)

def close_lanche(im, T, t0):                 # CLOSE: você vira o lanche (a cara dele bem perto)
    im.alpha_composite(room(night=True))
    im.alpha_composite(Image.new("RGBA", im.size, (20, 0, 10, 120)))
    sn = ease(clamp((T - wt(4, "lanche")) / 0.6))
    face(im, 540, 820, 1150 + 60 * sn, T, snarl=sn, glow_eyes=False)
    pose(im, "nervoso", 800, 1290, 400, T, shake=4 + 4 * sn)
    if sn > 0: txt(im, "LANCHE?", 540, 300, 120, (255, 90, 80))

def close_alivio(im, T, t0):                 # CLOSE: a boa notícia
    im.alpha_composite(dusk((60, 20, 110), (255, 170, 110), snow=False))
    pose(im, "feliz", 540, 1280, 1400, T)
    for j in range(5): sparkle(im, 200 + j * 170, 420 + 60 * math.sin(j + T * 2), T, j)

def aberto_selva(im, T, t0):                 # ABERTO: na natureza, o tigre caminha na floresta ao entardecer
    forest(im, T, gold=True)
    x = lerp(150, 700, clamp((T - t0) / 3.2))
    tig(im, x, 1150, 700, T, pose_="walk")
    kk = clamp((T - wt(5, "natureza")) / 0.35)
    if kk > 0: pill(im, "na natureza", 540, 420, "g", kk, 50)

def objeto_grafico(im, T, t0):               # OBJETO: tigres na Índia, 2006 x 2022
    im.alpha_composite(sky((20, 40, 30), (60, 110, 70)))
    d = ImageDraw.Draw(im)
    d.line([140, 1280, 940, 1280], fill=(255, 255, 255), width=8)
    for j, (yr, v, col, x) in enumerate((("2006", 1411, (255, 170, 70), 330), ("2022", 3682, (90, 255, 140), 750))):
        k = ease_out(clamp((T - t0 - 0.1 - 0.6 * j) / 0.9)); hgt = 780 * v / 3682 * k
        d.rounded_rectangle([x - 130, 1280 - hgt, x + 130, 1280], 24, fill=col)
        d.text((x, 1340), yr, font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(10, 5, 20))
        if k > 0.05: counter(im, T, t0 + 0.1 + 0.6 * j, v, br, x, 1280 - hgt - 70, 84, 0.9)
    paste_c(im, tiger_face(160), 330, 1280 - 780 * 1411 / 3682 * ease_out(clamp((T - t0 - 0.1) / 0.9)) - 190)
    paste_c(im, tiger_face(200), 750, 1280 - 780 * ease_out(clamp((T - t0 - 0.7) / 0.9)) - 210)
    txt(im, "TIGRES NA ÍNDIA", 540, 300, 84, HL)

def cta_fundo(im, T, t0):                    # fundo do cartão de sugestões (o Bit e o filhote)
    casa(im, night=True, dark=60)
    bpose(im, "feliz", 860, 1320, 300, T, rot=-8)
    tig(im, 220, 1340, 300, T, cub=True)

def final_porta(im, T, t0):                  # LOOP: alguém bate na porta... com uma caixinha (volta ao começo)
    im.alpha_composite(room(night=True))
    im.alpha_composite(Image.new("RGBA", im.size, (5, 0, 15, 100)))
    d = ImageDraw.Draw(im)
    knock = sum(math.exp(-((T - (t0 + 0.9 + 0.22 * j)) / 0.05) ** 2) for j in range(3))
    dx = 10 * knock * math.sin(T * 90)
    d.rectangle([300 + dx, 360, 780 + dx, 1240], fill=(110, 60, 40), outline=(60, 30, 20), width=10)
    for yy in (420, 820): d.rounded_rectangle([350 + dx, yy, 730 + dx, yy + 360], 14, outline=(80, 40, 28), width=8)
    d.ellipse([700 + dx, 800, 740 + dx, 840], fill=(230, 190, 90))
    paste_c(im, rad(300, (255, 220, 160), 0.25 + 0.2 * knock, 1.4), 540, 1240)
    k = ease(clamp((T - wt(7, "porta")) / 1.0))
    paste_c(im, rad(520, (255, 190, 110), 0.35 * k, 1.6), 540, 1180)
    gift_box(im, 760, 1250, 1.0, 0.0, T, peek=k)
    pose(im, "curioso", 330, 1230, 460, T, rot=-6)
    if knock > 0.3: txt(im, "TOC", 540 + 200 * math.sin(T * 3), 300, 110, HL)

SHOTS = [(0.0, abre_presente), (wt(0, "Ele"), objeto_1kg), (wt(0, "cabe"), close_mao),
         (SC[1], pedido_dennis),
         (SC[2], objeto_6meses), (wt(2, "30"), aberto_30kg), (wt(2, "7"), objeto_carne), (wt(2, "brincadeiras"), aberto_sofa), (wt(2, "marcas"), close_marcas),
         (SC[3], bit_emboscada), (wt(3, "pula"), aberto_pulo), (wt(3, "Tipo"), close_voce),
         (SC[4], objeto_2anos), (wt(4, "150"), aberto_150), (wt(4, "você"), close_lanche),
         (SC[5], close_alivio), (wt(5, "natureza"), aberto_selva), (wt(5, "Índia"), objeto_grafico),
         (SC[6], cta_fundo), (SC[7], final_porta)]
frame = make_film(SHOTS, None, HOOK=("E SE VOCÊ TIVESSE", "UM TIGRE EM CASA?"), overlay=True, cta_at=SC[6], cta_end=SC[7], art=cena)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (360 * cols, 640 * rows))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), ((j % cols) * 360, (j // cols) * 640))
        sh.save("test.png")
    elif sys.argv[1] == "render": render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio": print(film_soundtrack(frame))
    elif sys.argv[1] == "thumb": print(thumb("E SE VOCÊ TIVESSE UM TIGRE EM CASA?", "capa.png", art=cena))
    elif sys.argv[1] == "shots": print([round(s, 2) for s, _ in SHOTS])
