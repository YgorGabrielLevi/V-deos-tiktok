# "E se a CHUVA não parasse nunca mais?" — 03/12 — tema do Gabriel (chuva forte na região dele)
# abertura "você acorda e..." + linha do tempo (dia 1 / mês 1 / ano 1) com loop
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *
from sidekick import bit
from art import (glow, paste_at, ss, tube, curve, shade_mask, _edge_dark, sauropod, palm, plant_hd,
                 rain_layer, splashes, flood_water, bueiro_hd, geyser, house_hd, umbrella_hd, rain_gauge,
                 window_rain, lightning, bottle_hd)

def r10(v): return int(round(v / 10) * 10)
def pose(im, expr, x, y, size, T, **k): mascot_pose(im, expr, x, y, r10(size), T, **k)
def bpose(im, expr, x, y, size, T, **k): bit_pose(im, expr, x, y, r10(size), T, **k)
def txt(im, s, x, y, sz, col=(255, 255, 255), stroke=9):
    ImageDraw.Draw(im).text((x, y), s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(10, 5, 20))

_RAD = {}
def rad(r, col, s=0.8, p=1.6):
    k = (int(r / 4) * 4, col, s, p)
    if k not in _RAD: _RAD[k] = radial(k[0], col, s, p)
    return _RAD[k]

# ---------- céu de tempestade (nuvens em numpy, roxo do canal) ----------
_SKY = {}
def storm_sky(kind="night"):
    if kind in _SKY: return _SKY[kind]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = fbm(H // 4, W // 4, 6, 90, base=5); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    stops = {"night": [(0, (20, 12, 40)), (0.5, (55, 35, 90)), (1, (110, 80, 140))],
             "day": [(0, (60, 55, 95)), (0.5, (110, 105, 140)), (1, (170, 165, 190))],
             "sun": [(0, (70, 40, 120)), (0.5, (230, 130, 120)), (1, (255, 210, 150))],
             "trias": [(0, (40, 50, 60)), (0.5, (85, 105, 100)), (1, (150, 165, 140))]}[kind]
    col = colormap(np.clip(yy / 1300, 0, 1), stops)
    cloud = np.clip((n - 0.38) * 2.2, 0, 1) * np.clip(1 - yy / 1500, 0, 1)
    shade = np.clip(n * 1.4 - 0.2, 0, 1)
    ccol = np.array({"night": (75, 60, 110), "day": (150, 145, 170), "sun": (250, 170, 150), "trias": (120, 130, 125)}[kind], np.float32)
    col = col * (1 - cloud[..., None] * 0.8) + (ccol * (0.6 + 0.5 * shade[..., None])) * cloud[..., None] * 0.8
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    _SKY[kind] = img; return img

def sky(im, kind="night", T=0.0, drift=1):
    s = storm_sky(kind); off = int(T * 12 * drift) % W
    im.alpha_composite(s.crop((off, 0, W, H)), (0, 0))
    if off: im.alpha_composite(s.crop((0, 0, off, H)), (W - off, 0))

# ---------- quarto (abertura e loop) ----------
_ROOM = {}
def bedroom():
    if "r" in _ROOM: return _ROOM["r"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = fbm(H // 4, W // 4, 5, 33, base=6); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    wall = colormap(np.clip(yy / 1300, 0, 1), [(0, (35, 25, 60)), (1, (70, 50, 95))]) * (0.9 + 0.12 * n)[..., None]
    wall *= (0.96 + 0.04 * (np.sin(xx / 18) > 0.7))[..., None]
    floor = colormap(n, [(0, (45, 30, 40)), (1, (75, 50, 55))]) * (0.8 + 0.3 * np.clip((yy - 1300) / 600, 0, 1))[..., None]
    col = np.where((yy < 1300)[..., None], wall, floor)
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    _ROOM["r"] = img; return img

WIN = (150, 230, 930, 950)      # janela grande
def window_view(im, T, flash_at=(), x_bolt=700):
    x0, y0, x1, y1 = WIN
    view = Image.new("RGBA", (x1 - x0, y1 - y0))
    sky(view, "night", T)
    for j, hx in enumerate((-40, 200, 430, 640)):                        # casas da rua lá fora
        view.alpha_composite(house_hd(260, 300, j, True), (hx, 470))
    a = 0
    for tf in flash_at: a = max(a, lightning(view, T, tf, x_bolt - x0, 0, 420, seed=int(tf * 10)))
    rain_layer(view, T, 1.1, 14)
    view.alpha_composite(window_rain(view.width, view.height, T))
    im.alpha_composite(view, (x0, y0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], 20, outline=(225, 215, 235), width=28)
    d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(225, 215, 235), width=20)
    d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=(225, 215, 235), width=20)
    d.rectangle([x0 - 60, y1 + 20, x1 + 60, y1 + 50], fill=(200, 190, 215))
    return a

def bed(im, y=1330):
    def draw(d, lay, k):
        d.rounded_rectangle([0, 120 * k, 1000 * k, 420 * k], int(40 * k), fill=(255, 255, 255, 255))
        d.rounded_rectangle([20 * k, 0, 140 * k, 470 * k], int(30 * k), fill=(255, 255, 255, 255))
    m = ss(1000, 470, draw).getchannel("A")
    spr = shade_mask(m, (110, 70, 60), (70, 45, 40), seed=2, tex=0.25)
    spr.alpha_composite(_edge_dark(m, 4, (35, 20, 20)))
    im.alpha_composite(spr, (60, y - 300))

def blanket(im, y=1330):
    def draw(d, lay, k):
        d.rounded_rectangle([140 * k, 0, 1060 * k, 230 * k], int(70 * k), fill=(255, 255, 255, 255))
    m = ss(1080, 240, draw).getchannel("A")
    spr = shade_mask(m, (120, 150, 230), (60, 80, 160), seed=8, tex=0.2)
    d = ImageDraw.Draw(spr)
    for j in range(6): d.arc([200 + j * 140, 40, 330 + j * 140, 160], 200, 330, fill=(150, 180, 250, 120), width=6)
    spr.alpha_composite(_edge_dark(m, 4, (30, 35, 80)))
    im.alpha_composite(spr, (0, y - 130))

def quarto(im, T, t0, loop=False):            # ABERTO: você acorda — trovão na janela, chuva no vidro
    im.alpha_composite(bedroom())
    a = window_view(im, T, flash_at=(t0 + 0.0, t0 + 2.6) if not loop else (t0 + 0.9,))
    if a > 0: im.alpha_composite(Image.new("RGBA", im.size, (200, 190, 255, int(60 * a))))
    bed(im)
    up = ease_out_back(clamp((T - t0 - (0.1 if not loop else 0.6)) / 0.4))
    pose(im, "choque" if up > 0.5 else "curioso", 420, 1270 - 170 * up, 520, T, rot=-8 * (1 - up), shake=4 * up if T - t0 < 1.2 else 0)
    blanket(im)
    paste_c(im, rad(380, (150, 170, 255), 0.18, 1.5), 540, 600)

def quarto_ini(im, T, t0): quarto(im, T, t0)
def quarto_fim(im, T, t0): quarto(im, T, t0, loop=True)

# ---------- objetos ----------
def calendar(im, T, t0, top, big, x=540, y=820, col=(70, 120, 220)):
    e = ease_out_back(clamp((T - t0) / 0.45))
    lay = Image.new("RGBA", (720, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 719, 639], 40, fill=(250, 250, 245))
    d.rounded_rectangle([0, 0, 719, 170], 40, fill=col); d.rectangle([0, 120, 719, 170], fill=col)
    d.text((360, 90), top, font=font(84), fill=(255, 255, 255), anchor="mm")
    d.text((360, 410), big, font=font(250), fill=(30, 20, 40), anchor="mm")
    wet = window_rain(720, 640, T, seed=5)                              # papel respingado
    lay.alpha_composite(Image.fromarray(np.minimum(np.asarray(wet), np.dstack([np.full((640, 720, 3), 255, np.uint8), np.asarray(lay.getchannel("A"))])), "RGBA"))
    paste_c(im, lay.rotate(3 * math.sin(T * 1.5), resample=Image.BICUBIC, expand=True), x, y, clamp((T - t0) * 4), max(0.05, e))

def cal_shot(top, big, col, kind="night", level=None):
    def fn(im, T, t0):
        sky(im, kind, T)
        if level: flood_water(im, T, level, "night" if kind == "night" else "mud")
        calendar(im, T, t0, top, big, col=col)
        rain_layer(im, T, 1.0, 12)
    return fn

def objeto_2mi(im, T, t0):                    # OBJETO: 2.000.000 de anos (contador sob a chuva)
    sky(im, "night", T)
    paste_c(im, rad(520, (120, 140, 255), 0.3, 1.5), 540, 820)
    counter(im, T, t0, 2000000, br, 540, 760, 170, 1.0)
    k = clamp((T - t0 - 0.5) / 0.3)
    if k > 0: pill(im, "ANOS DE CHUVA", 540, 950, "w", k, 64)
    rain_layer(im, T, 1.3, 12)
    lightning(im, T, t0 + 0.05, 860, 0, 600, seed=4)
    pose(im, "choque", 540, 1330, 420, T, shake=3)

def close_bueiro(im, T, t0):                  # CLOSE/OBJETO: o bueiro desiste e devolve a água
    sky(im, "day", T)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1180, W, H], fill=(85, 80, 95))                       # calçada
    d.rectangle([0, 1180, W, 1210], fill=(150, 145, 160))
    b = bueiro_hd(1.25); im.alpha_composite(b, (int(540 - b.width / 2), 1240))
    k = ease_out(clamp((T - t0 - 0.25) / 0.5))
    if k > 0: geyser(im, T, 540, 1300, 640, 760 * k, 1.0)
    flood_water(im, T, 1520 - 120 * k, "mud")
    pose(im, "nervoso", 880, 1480 - 120 * k, 300, T, shake=3)
    rain_layer(im, T, 1.2, 10)

_STREET = {}
def street_bg():
    if "s" in _STREET: return _STREET["s"]
    img = Image.new("RGBA", (W, H)); sky(img, "night")
    for j, (hx, hy, hw, hh) in enumerate(((-80, 760, 380, 460), (250, 700, 420, 520), (620, 740, 400, 480), (900, 780, 360, 420))):
        img.alpha_composite(house_hd(hw, hh, j + 2, True), (hx, hy))
    d = ImageDraw.Draw(img)
    for x in (230, 850):                                                # postes com luz
        d.rectangle([x - 8, 640, x + 8, 1260], fill=(40, 35, 55))
        d.rounded_rectangle([x - 50, 620, x + 10, 650], 10, fill=(40, 35, 55))
        paste_c(img, radial(220, (255, 210, 140), 0.45, 1.6), x - 30, 660)
    d.rectangle([0, 1220, W, H], fill=(45, 40, 55))
    _STREET["s"] = img; return img

def tire(im, x, y, s, T):
    def draw(d, lay, k):
        d.ellipse([0, 0, 420 * k, 150 * k], fill=(255, 255, 255, 255))
    m = ss(420, 150, draw).getchannel("A")
    spr = shade_mask(m, (60, 60, 70), (20, 20, 28), seed=4, tex=0.3)
    ImageDraw.Draw(spr).ellipse([110, 40, 310, 100], fill=(0, 0, 0, 0))
    spr.alpha_composite(_edge_dark(m, 4, (10, 10, 12)))
    paste_c(im, spr, x, y, 1, s)

def aberto_rua(im, T, t0):                    # ABERTO: a rua vira rio; você boiando numa boia de pneu
    im.alpha_composite(street_bg())
    k = ease(clamp((T - t0) / 2.2))
    lvl = 1300 - 260 * k
    x = lerp(300, 640, clamp((T - t0) / 2.6)); y = lvl + 30 + 12 * math.sin(T * 2.4)
    pose(im, "nervoso", x, y - 150, 380, T, rot=6 * math.sin(T * 2))
    flood_water(im, T, lvl, "night")
    tire(im, x, y + 10, 1.0, T)
    for j in range(3):                                                  # coisas boiando
        bx = (j * 380 + T * 120) % (W + 200) - 100
        ImageDraw.Draw(im).rounded_rectangle([bx - 40, lvl + 50 + 30 * j, bx + 40, lvl + 90 + 30 * j], 10, fill=(160, 120, 80))
    rain_layer(im, T, 1.2, 14)
    splashes(im, T, lvl + 40, H - 300, 30)

def close_porta(im, T, t0):                   # CLOSE: a água entra por baixo da porta e sobe
    im.alpha_composite(bedroom())
    d = ImageDraw.Draw(im)
    d.rectangle([600, 420, 1000, 1310], fill=(110, 70, 50), outline=(60, 35, 25), width=12)
    for yy in (470, 880): d.rounded_rectangle([640, yy, 960, yy + 360], 12, outline=(80, 50, 35), width=8)
    d.ellipse([630, 860, 670, 900], fill=(230, 190, 90))
    k = ease(clamp((T - t0) / 1.6))
    for j in range(10):                                                 # filetes entrando pela fresta
        xj = 610 + j * 40; ph = (T * 2 + j * 0.37) % 1
        d.ellipse([xj - 14, 1300 + 40 * ph, xj + 14, 1320 + 40 * ph], fill=(150, 120, 80, int(200 * (1 - ph))))
    flood_water(im, T, 1400 - 200 * k, "mud", bob=6)
    pose(im, "nervoso", 330, 1080 - 60 * k, 900, T, shake=4)

def bit_milimetro(im, T, t0):                 # BIT: 1 mm de chuva = 1 litro por metro quadrado
    sky(im, "day", T)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1200, W, H], fill=(80, 90, 85))
    # quadrado de 1 m x 1 m em perspectiva
    q = [(250, 1160), (830, 1160), (930, 1420), (150, 1420)]
    d.polygon(q, fill=(120, 170, 220)); d.line(q + [q[0]], fill=(255, 255, 255), width=8)
    txt(im, "1 m²", 540, 1300, 70)
    k = clamp((T - t0 - 0.3) / 2.2)                                     # garrafa de 1 litro enchendo
    bx, by = 330, 900
    hh = int(300 * k)
    if hh > 0: d.rounded_rectangle([bx - 70, by + 165 - hh, bx + 70, by + 165], 40, fill=(80, 160, 255, 230))
    paste_c(im, bottle_hd(1.0), bx, by - 60)
    txt(im, "1 LITRO", bx, by + 250, 60, HL)
    rain_layer(im, T, 0.8, 8)
    explica(im, T, t0 + 0.1, "MILÍMETRO DE CHUVA", "1 litro de água em cada metro quadrado de chão", x=800, y=760, size=280,
            dur=wt(2, "recorde") - t0 - 0.35)

def objeto_recorde(im, T, t0):                # OBJETO: pluviômetro gigante — 1.825 mm num dia (mais alto que você)
    sky(im, "night", T)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1380, W, H], fill=(40, 35, 55))
    hpx = 1000; k = ease_out(clamp((T - t0 - 0.2) / 2.6))
    rain_gauge(im, T, 400, 1380, hpx, k, w=190)
    for j in range(0, 2001, 250):                                       # régua
        y = 1380 - hpx * j / 1825
        if y < 330: continue
        d.line([505, y, 545, y], fill=(255, 255, 255), width=5)
        d.text((560, y), f"{j}", font=font(34), fill=(230, 230, 240), anchor="lm")
    pose(im, "choque", 800, 1380 - 105, 210, T, shake=2)                # você ~1 m (escala)
    d.line([930, 1380, 930, 1380 - 210 * 0.9], fill=(255, 255, 255, 160), width=4)
    counter(im, T, t0 + 0.2, 1825, br, 540, 230, 140, 2.6, suffix=" mm")
    kk = clamp((T - wt(2, "num")) / 0.3)
    if kk > 0: pill(im, "Ilha da Reunião, 1966 · em 24 h", 540, 360, "w", kk, 44)
    rain_layer(im, T, 1.2, 12)
    bpose(im, "alerta", 960, 1300, 170, T, rot=-8)

def objeto_solo(im, T, t0):                   # OBJETO: corte do solo — os poros enchendo de água (encharcado)
    sky(im, "day", T)
    yy, xx = np.mgrid[0:1100, 0:W].astype(np.float32)
    if "solo" not in _SKY:
        n = fbm(275, 270, 5, 61, base=6); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, 1100), Image.BICUBIC)).astype(np.float32) / 255
        _SKY["solo"] = n
    n = _SKY["solo"]
    col = colormap(np.clip(yy / 1100, 0, 1), [(0, (120, 80, 50)), (0.5, (95, 60, 40)), (1, (60, 40, 30))]) * (0.8 + 0.35 * n)[..., None]
    k = ease(clamp((T - t0) / 2.0))
    pores = np.clip((n - 0.55) * 6, 0, 1)
    wet = (yy < 1100 * k)[..., None] * pores[..., None]
    col = col * (1 - wet) + np.array([70, 140, 220]) * wet
    im.alpha_composite(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA"), (0, 820))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 800, W, 830], fill=(70, 120, 60))
    if k > 0.6: flood_water(im, T, 800 - 60 * (k - 0.6) / 0.4, "mud", bob=5, rings=True)
    kk = clamp((T - t0 - 0.4) / 0.3)
    if kk > 0: pill(im, "solo encharcado: 100% cheio", 540, 330, "b" if False else "w", kk, 48)
    rain_layer(im, T, 1.1, 10)

_HILL = {}
def hill_bg():
    if "h" in _HILL: return _HILL["h"]
    img = Image.new("RGBA", (W, H)); sky(img, "day")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    prof = 520 + 0.55 * xx + 60 * np.sin(xx / 140)                    # encosta subindo para a esquerda
    m = (yy > prof).astype(np.float32)
    n = fbm(H // 4, W // 4, 5, 72, base=6); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    col = colormap(n, [(0, (50, 80, 45)), (1, (95, 130, 70))]) * (0.75 + 0.3 * np.clip((yy - prof) / 600, 0, 1))[..., None]
    img.alpha_composite(Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), "RGBA"))
    _HILL["h"] = img; return img

def tree(s=1.0, seed=1):
    def draw(d, lay, k):
        S = s * k; rnd = random.Random(seed)
        d.rectangle([110 * S, 200 * S, 130 * S, 380 * S], fill=(255, 255, 255, 255))
        for q in range(6):
            cx, cy, r = 120 * S + rnd.uniform(-60, 60) * S, 150 * S + rnd.uniform(-60, 50) * S, rnd.uniform(50, 80) * S
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    m = ss(240 * s, 380 * s, draw).getchannel("A")
    spr = shade_mask(m, (70, 140, 60), (30, 70, 35), seed=seed, tex=0.35)
    spr.alpha_composite(_edge_dark(m, 3, (20, 40, 20)))
    return spr
_TREES = [tree(1.0, j) for j in range(5)]

def aberto_morro(im, T, t0):                  # ABERTO: o morro encharcado escorrega (lama descendo)
    im.alpha_composite(hill_bg())
    k = clamp((T - t0 - 0.2) / 1.6)
    for j, (tx, s) in enumerate(((120, 1.0), (300, 0.9), (470, 0.8))):   # árvores escorregando com a lama
        base = 520 + 0.55 * tx + 60 * math.sin(tx / 140)
        dx, dy = 260 * ease(k) * (1 - j * 0.2), 160 * ease(k) * (1 - j * 0.2)
        spr = _TREES[j].rotate(-25 * ease(k), resample=Image.BICUBIC, expand=True)
        paste_c(im, spr, tx + dx, base - 160 + dy, 1, s)
    yy, xx = np.mgrid[0:H - 500, 0:W].astype(np.float32); yy += 500
    prof = 520 + 0.55 * xx + 60 * np.sin(xx / 140)
    front = 120 + 900 * ease(k)
    mud = ((yy > prof - 30) & (yy < prof + 140 + 120 * k) & (xx < front)).astype(np.float32)
    n = fbm(64, 128, 4, 5, base=6)
    nn = n[(yy.astype(np.int32) // 22 + int(T * 8)) % 64, (xx.astype(np.int32) // 9 - int(T * 30)) % 128]
    col = colormap(nn, [(0, (70, 42, 25)), (0.5, (120, 80, 45)), (1, (175, 130, 80))]) * (0.8 + 0.3 * np.clip((yy - prof) / 160, 0, 1))[..., None]
    a = mud * np.clip((front - xx) / 60, 0, 1) * clamp(k * 4)
    im.alpha_composite(Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA"), (0, 500))
    pose(im, "choque", 880, 860, 260, T, shake=3)
    rain_layer(im, T, 1.2, 14)
    if k > 0: mark("rumble", T)

def aberto_mar(im, T, t0):                    # ABERTO: ano 1 — a cidade virou mar; só os telhados de fora
    sky(im, "night", T, drift=2)
    for j, (hx, hy) in enumerate(((-60, 1000), (300, 960), (640, 1010), (880, 980))):
        im.alpha_composite(house_hd(380, 460, j + 6, True), (hx, hy))
    flood_water(im, T, 1150, "sea", bob=24)
    x = lerp(150, 520, clamp((T - t0) / 2.5)); y = 1260 + 18 * math.sin(T * 2)
    def raft(d, lay, k):
        for j in range(5): d.rounded_rectangle([j * 70 * k, 0, (j * 70 + 62) * k, 220 * k], int(20 * k), fill=(255, 255, 255, 255))
    m = ss(350, 220, raft).getchannel("A")
    rs = shade_mask(m, (190, 140, 90), (120, 80, 50), seed=3, tex=0.4); rs.alpha_composite(_edge_dark(m, 4, (60, 35, 20)))
    rs = rs.resize((350, 90))
    pose(im, "nervoso", x, y - 150, 280, T, rot=5 * math.sin(T * 2))
    paste_c(im, rs, x, y)
    um = umbrella_hd(300, (230, 60, 90), 10)
    paste_c(im, um, x + 70, y - 250)
    rain_layer(im, T, 1.3, 16)
    k = clamp((T - wt(4, "mares")) / 0.3)
    if k > 0: pill(im, "rios viram mares", 540, 380, "w", k, 52)

_MOLD = {}
def mold_layer(seed=4):
    if seed in _MOLD: return _MOLD[seed]
    n = fbm(H // 4, W // 4, 6, seed, base=4); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    _MOLD[seed] = n; return n

def close_mofo(im, T, t0):                    # CLOSE: o mofo engole as casas (cresce na parede atrás de você)
    im.alpha_composite(bedroom())
    k = ease(clamp((T - t0) / 1.8))
    n = mold_layer()
    a = np.clip((n - (0.75 - 0.4 * k)) * 14, 0, 1)
    if "fine" not in _MOLD:
        f = fbm(H // 2, W // 2, 4, 12, base=3); _MOLD["fine"] = np.asarray(Image.fromarray((f * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    f = _MOLD["fine"]
    col = colormap(np.clip(n * 1.2, 0, 1), [(0, (30, 55, 25)), (0.6, (75, 105, 45)), (1, (150, 160, 90))]) * (0.55 + 0.7 * f)[..., None]
    a = a * np.clip((f - 0.3) * 3, 0.35, 1)
    im.alpha_composite(Image.fromarray(np.dstack([col, a * 230]).astype(np.uint8), "RGBA"))
    rnd = random.Random(2); d = ImageDraw.Draw(im)
    for j in range(40):                                                 # bolinhas de mofo
        x, y, r = rnd.uniform(0, W), rnd.uniform(200, 1300), rnd.uniform(6, 22) * k
        if rnd.random() < k: d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 140, 70, 200))
    pose(im, "nervoso", 540, 1250, 1100, T, shake=3)
    for j in range(6):                                                  # manchinhas no próprio mascote
        if j / 6 < k:
            x, y = 380 + (j * 97) % 320, 1050 + (j * 61) % 300
            paste_c(im, rad(40, (90, 130, 60), 0.85, 1.2), x, y)

def objeto_planta(im, T, t0):                 # OBJETO: nenhuma plantação aguenta — a muda afoga
    sky(im, "day", T)
    k = ease(clamp((T - t0) / 1.8))
    rnd = random.Random(1)
    for j in range(6):                                                  # fileira de plantas murchando
        x = 120 + j * 170; s = 0.5
        paste_c(im, plant_hd(min(1, k * 1.2), T, s), x, 1080 + (j % 2) * 30)
    paste_c(im, plant_hd(k, T, 1.0), 540, 1050)
    flood_water(im, T, 1300 - 330 * k, "mud")
    rain_layer(im, T, 1.2, 12)

def close_alivio(im, T, t0):                  # CLOSE: a boa notícia (o céu abre)
    sky(im, "sun", T)
    for j in range(7):
        a = -60 + j * 20 + 4 * math.sin(T + j)
        ray = Image.new("RGBA", (120, 1500), (255, 240, 200, 50)).rotate(a, expand=True, resample=Image.BICUBIC)
        paste_c(im, ray.filter(ImageFilter.GaussianBlur(20)), 540, 300)
    paste_c(im, rad(380, (255, 240, 190), 0.8, 1.5), 540, 300)
    pose(im, "feliz", 540, 1250, 1250, T)
    for j in range(5): sparkle(im, 200 + j * 170, 520 + 60 * math.sin(j + T * 2), T, j)

def objeto_230(im, T, t0):                    # OBJETO: há 230 milhões de anos
    sky(im, "trias", T)
    paste_c(im, rad(500, (200, 255, 200), 0.25, 1.5), 540, 800)
    counter(im, T, t0, 230, br, 540, 760, 260, 0.9)
    k = clamp((T - t0 - 0.3) / 0.3)
    if k > 0: pill(im, "MILHÕES DE ANOS ATRÁS", 540, 960, "w", k, 58)
    bpose(im, "feliz", 540, 1330, 330, T)
    rain_layer(im, T, 0.9, 10)

_TRI = {}
def trias_bg():
    if "t" in _TRI: return _TRI["t"]
    img = Image.new("RGBA", (W, H)); sky(img, "trias")
    for j, (x, h, s) in enumerate(((80, 820, 1), (900, 900, 2), (720, 650, 3))):
        p = palm(h, s, (30, 60, 40)); img.alpha_composite(p, (int(x - p.width / 2), 1300 - p.height))
    img.alpha_composite(Image.new("RGBA", (W, H - 1300), (55, 75, 45, 255)), (0, 1300))
    _TRI["t"] = img; return img

def aberto_dinos(im, T, t0):                  # ABERTO: os dinossauros começam a dominar (na chuva)
    im.alpha_composite(trias_bg())
    flood_water(im, T, 1330, "sea", bob=8)
    x = lerp(-150, 520, clamp((T - t0) / 2.6))
    sp = sauropod(760); paste_c(im, sp, x, 1180 + 6 * math.sin(T * 5))
    sp2 = sauropod(420, True); paste_c(im, sp2, 900 - 60 * clamp((T - t0) / 2.6), 1200)
    um = umbrella_hd(260, (255, 200, 60), -8)
    pose(im, "rindo", 820, 1260, 240, T)
    paste_c(im, um, 860, 1090)
    rain_layer(im, T, 1.0, 10)
    k = clamp((T - wt(5, "dinossauros")) / 0.3)
    if k > 0: pill(im, "a era dos dinossauros começa", 540, 380, "g", k, 58)

def cta_fundo(im, T, t0):                     # fundo do cartão: o Bit de guarda-chuva
    sky(im, "night", T)
    flood_water(im, T, 1500, "night")
    paste_c(im, umbrella_hd(300, (90, 220, 230), 8), 890, 700)
    bpose(im, "feliz", 880, 860, 240, T, rot=6)
    rain_layer(im, T, 1.0, 12)

# ---------- CAPA: você boiando na rua alagada, guarda-chuva, raio; Bit no canto num caixote ----------
def cena(im, T=0.5):
    im.alpha_composite(street_bg())
    lightning(im, 0.05, 0.0, 760, 0, 700, seed=3)
    flood_water(im, 1.0, 1180, "night", bob=16)
    pose(im, "choque", 470, 1150, 520, T, rot=-6, shake=0, breathe=False)
    tire(im, 470, 1330, 1.5, T)
    paste_c(im, umbrella_hd(420, (230, 60, 90), 14), 660, 900)
    ImageDraw.Draw(im).rounded_rectangle([780, 1290, 980, 1370], 14, fill=(170, 120, 70), outline=(90, 60, 30), width=6)
    bpose(im, "alerta", 880, 1200, 220, T, rot=8)
    rain_layer(im, 0.3, 1.2, 14)

def w(pi, word, occ=0): return wt(pi, word, occ)

SHOTS = [(0.0, quarto_ini), (w(0, "2"), objeto_2mi),
         (SC[1], cal_shot("DIA", "1", (70, 120, 220))), (w(1, "bueiros"), close_bueiro), (w(1, "rua"), aberto_rua), (w(1, "água"), close_porta),
         (SC[2], bit_milimetro), (w(2, "recorde"), objeto_recorde),
         (SC[3], cal_shot("MÊS", "1", (220, 120, 40), "day", 1600)), (w(3, "chão"), objeto_solo), (w(3, "morros"), aberto_morro),
         (SC[4], cal_shot("ANO", "1", (200, 40, 60), "night", 1450)), (w(4, "rios"), aberto_mar), (w(4, "mofo"), close_mofo), (w(4, "nenhuma"), objeto_planta),
         (SC[5], close_alivio), (w(5, "230"), objeto_230), (w(5, "foi"), aberto_dinos),
         (SC[6], cta_fundo), (SC[7], quarto_fim)]
frame = make_film(SHOTS, None, HOOK=("E SE A CHUVA", "NÃO PARASSE?"), overlay=True, cta_at=SC[6], cta_end=SC[7], art=cena)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (360 * cols, 640 * rows))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), ((j % cols) * 360, (j // cols) * 640))
        sh.save("test.png")
    elif sys.argv[1] == "render": render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio": print(film_soundtrack(frame))
    elif sys.argv[1] == "thumb": print(thumb("E SE A CHUVA NÃO PARASSE NUNCA MAIS?", "capa.png", art=cena))
    elif sys.argv[1] == "shots": print([round(s, 2) for s, _ in SHOTS])
