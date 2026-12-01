# "E se um METEORO atingisse a Terra?" — 01/12 — contagem regressiva + linha do tempo, com o Bit
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *
from sidekick import bit

def w(word, occ=0): return tw(find_word(word, occ))

_RAD = {}
def rad(r, col, s=0.8, p=1.6):
    k = (int(r / 4) * 4, col, s, p)
    if k not in _RAD: _RAD[k] = radial(k[0], col, s, p)
    return _RAD[k]
def r10(v): return int(round(v / 10) * 10)
def pose(im, expr, x, y, size, T, **k): mascot_pose(im, expr, x, y, r10(size), T, **k)
def bpose(im, expr, x, y, size, T, **k): bit_pose(im, expr, x, y, r10(size), T, **k)
def txt(im, s, x, y, sz, col=(255, 255, 255), stroke=9):
    ImageDraw.Draw(im).text((x, y), s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(10, 5, 20))


from scenery import _panel
_P2 = {}
def panel2(im, T, t0, lines, x=540, y=760, col=(70, 255, 140), sz=360):
    key = (tuple(lines), col, sz)
    if key not in _P2: _P2[key] = _panel(lines, col, 900, 140 + 150 * len(lines), sz)
    lay = _P2[key]; e = ease_out_back(clamp((T - t0) / 0.45))
    paste_c(im, rad(480, col, 0.2, 1.5), x, y, 1)
    paste_c(im, lay.rotate(3 * math.sin(T * 1.2), resample=Image.BICUBIC, expand=True), x, y, clamp((T - t0) * 4), max(0.05, e))

# ---------- a rocha e o meteoro (do teste aprovado) ----------
# ---------- meteoro e rochas (versão caprichada: art.py) ----------
from art import meteor_hd, rock_hd, sauropod, palm, big_wave, crater_scene, bomb_icon, plant_hd, dart_ship, glow, paste_at
def meteor(im, x, y, r, T, ang=35, hot=0.0): meteor_hd(im, x, y, r, T, ang, hot)
def cold_rock(r): return rock_hd(r10(r), 9, hot=False, cold=True)
def fireball(im, x, y, r, T, ang=60): meteor_hd(im, x, y, r, T, ang, 0.85, embers=False, seed=int(x) % 5)

# ---------- cenários ----------
def skyline(d, y, col=(14, 10, 26), lit=0.5, seed=3):
    rnd = random.Random(seed); x = -20
    while x < W:
        bw = rnd.uniform(50, 120); bh_ = rnd.uniform(90, 340)
        d.rectangle([x, y - bh_, x + bw, y], fill=col)
        for wy in range(int(y - bh_ + 20), int(y - 10), 34):
            for wx in range(int(x + 10), int(x + bw - 14), 26):
                if rnd.random() < lit: d.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 210, 120, 200))
        x += bw + rnd.uniform(4, 16)
    d.rectangle([0, y, W, H], fill=col)

_SKY = {}
def sky(top, bot):
    k = (top, bot)
    if k not in _SKY: _SKY[k] = Image.fromarray(make_bg(top, bot)).convert("RGBA")
    return _SKY[k]

_DUST = {}
def dust_layer(seed=1):
    if seed not in _DUST:
        n = fbm(480, 270, 5, seed, base=4)
        col = colormap(n, [(0, (60, 55, 55)), (1, (140, 125, 115))])
        a = np.clip((n - 0.25) * 1.6, 0, 1)
        img = np.dstack([np.clip(col, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)])
        _DUST[seed] = Image.fromarray(img, "RGBA").resize((W + 400, H), Image.BICUBIC)
    return _DUST[seed]

def ground(d, y, col=(40, 25, 30)):
    d.rectangle([0, y, W, H], fill=col)

# ---------- CAPA / ABERTURA: o meteoro chegando, mascote em choque e o Bit apontando ----------
def cena(im):
    lay = Image.new("RGBA", (2 * W, 2 * H), (0, 0, 0, 0))
    paste_c(lay, atmosphere(860), W, 2 * 1750, 1); paste_c(lay, earth(860), W, 2 * 1750, 1)
    small = lay.resize((W, H), Image.LANCZOS); im.alpha_composite(small)
    paste_c(im, rad(520, (255, 150, 60), 0.45, 1.6), 760, 820)
    meteor(im, 760, 820, 170, 0.3, ang=38, hot=0.25)
    debris(im, 0.4, 6, 0.6, seed=12, blur=False, size=(14, 34), xs=(600, 1000))
    mascot_pose(im, "choque", 330, 1180, 520, 0.2, rot=-8, shake=0, breathe=False, blink=False)
    paste_c(im, bit("alerta", 300).rotate(8, resample=Image.BICUBIC, expand=True), 900, 1380)

# ---------- planos ----------
def objeto_contagem(im, T, t0):              # OBJETO: contagem regressiva + o meteoro ao longe
    im.alpha_composite(nebula(8))
    meteor(im, 820, 330, 40, T)
    digital_clock(im, T, t0 + 0.2, 10 / 60, 540, 850, countdown=True, dur=w("70") - t0 - 0.5)
    pose(im, "choque", 250, 1250, 300, T, shake=3)

def aberto_meteoro(im, T, t0):               # ABERTO: a rocha gigante vindo para a Terra
    im.alpha_composite(nebula(12))
    paste_c(im, atmosphere(), 540, 1750, 1, 1.6); paste_c(im, earth(), 540, 1750, 1, 1.6)
    k = ease(clamp((T - t0) / 2.6)); r = 90 + 120 * k
    meteor(im, 760 - 260 * k, 420 + 380 * k, r, T)
    speed_lines(im, T, 14, 0.9, 100, 980, (255, 220, 180))
    counter(im, T, t0 + 0.05, 70000, br, 540, 330, 118, 1.0, suffix=" km/h")

def aberto_ceu(im, T, t0):                   # ABERTO: o céu mais brilhante que o Sol
    k = ease(clamp((T - t0) / 3.0))
    im.alpha_composite(dusk((90, 40, 60), (255, 200, 120), snow=False))
    paste_c(im, rad(700, (255, 240, 200), 0.5 + 0.5 * k, 1.3), 700, 520, 1, 1 + k)
    meteor(im, 700, 520, 110 + 60 * k, T, ang=60, hot=0.5 + 0.5 * k)
    d = ImageDraw.Draw(im); skyline(d, 1320, (25, 15, 30), 0.3)
    im.alpha_composite(Image.new("RGBA", im.size, (255, 245, 220, int(110 * k))))
    pose(im, "choque", 330, 1180, 360, T, rot=-12)
    kk = clamp((T - w("brilhante")) / 0.35)
    if kk > 0: pill(im, "mais forte que o Sol", 640, 900, "w", kk, 46)

def bit_asteroide(im, T, t0):                # BIT: rocha espacial = asteroide
    im.alpha_composite(nebula(19))
    a = T * 12
    paste_c(im, cold_rock(150).rotate(a, resample=Image.BICUBIC), 760, 500)
    pose(im, "curioso", 270, 620, 280, T, rot=6 * math.sin(T * 2))
    explica(im, T, t0 + 0.1, "ASTEROIDE", "rocha que viaja pelo espaço", dur=w("Quando") - t0 - 0.3)

def bit_meteoro(im, T, t0):                  # BIT: entrou no ar pegando fogo = meteoro
    im.alpha_composite(nebula(23))
    paste_c(im, atmosphere(), 540, 2000, 1, 2.2); paste_c(im, earth(), 540, 2000, 1, 2.2)
    k = ease(clamp((T - t0) / 2.4))
    meteor(im, 260 + 260 * k, 300 + 260 * k, 80, T, ang=40, hot=0.2 + 0.5 * k)
    bpose(im, "feliz", 820, 760, 360, T, rot=-6)
    pose(im, "choque", 300, 1100, 280, T)
    kk = clamp((T - w("meteoro")) / 0.3)
    if kk > 0: pill(im, "METEORO = asteroide em chamas", 540, 1380, "w", kk, 42)

def objeto_segundo0(im, T, t0):              # OBJETO: SEGUNDO 0
    im.alpha_composite(sky((60, 10, 10), (255, 120, 40)))
    panel2(im, T, t0, ["SEGUNDO", "ZERO"], 540, 700, (255, 80, 60))
    meteor(im, 540, 1220 - 300 * (1 - ease(clamp((T - t0) / 1.4))), 120, T, ang=70, hot=0.6)

def aberto_impacto(im, T, t0):               # ABERTO: o clarão e a onda de choque
    im.alpha_composite(sky((40, 10, 20), (255, 150, 60)))
    d = ImageDraw.Draw(im)
    k = clamp((T - t0) / 2.2)
    for j in range(4):
        rr = 200 + 1300 * clamp(k - j * 0.12)
        d.ellipse([540 - rr, 1300 - rr * 0.35, 540 + rr, 1300 + rr * 0.35], outline=(255, 230, 180, int(220 * (1 - k))), width=14)
    paste_c(im, rad(700, (255, 250, 230), 1.0 - 0.5 * k, 1.1), 540, 1250)
    d = ImageDraw.Draw(im); skyline(d, 1380, (20, 10, 20), 0.0, seed=7)
    debris(im, T, 12, 0.8, seed=3, size=(20, 60))
    pose(im, "choque", 540, 900, 380, T, shake=7, rot=-10 * math.sin(T * 9))
    if T - t0 < 0.15: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(255 * (1 - (T - t0) / 0.15)))))

def objeto_bombas(im, T, t0):                # OBJETO: um bilhão de bombas atômicas
    im.alpha_composite(nebula(30, [(0, (10, 5, 5)), (0.6, (60, 20, 15)), (1, (150, 60, 30))]))
    b = bomb_icon(130)
    for j in range(24):
        x, y = 190 + (j % 6) * 140, 640 + (j // 6) * 150
        e = ease_out_back(clamp((T - t0 - 0.04 * j) / 0.4))
        if e > 0.02: paste_c(im, b, x, y + 6 * math.sin(T * 3 + j), clamp(e * 2), max(0.05, e))
    counter(im, T, t0 + 0.1, 1, br, 540, 380, 190, 0.4, suffix=" BILHÃO")
    pose(im, "nervoso", 540, 1300, 300, T, shake=2)

def aberto_cratera(im, T, t0):               # ABERTO: a cratera de 180 km (relevo e lava em numpy)
    im.alpha_composite(crater_scene())
    paste_c(im, rad(300, (255, 140, 50), 0.45 + 0.15 * math.sin(T * 3), 1.4), 540, 1150)
    rnd = random.Random(5)
    for j in range(8):                                           # fumaça subindo da cratera
        ph = (T * 0.25 + j / 8) % 1
        g = glow(90 + 120 * ph, (90, 70, 70), 0.45 * (1 - ph), 1.3)
        paste_at(im, g, 540 + rnd.uniform(-220, 220) + 60 * ph - g.width / 2, 1120 - 650 * ph - g.height / 2)
    d = ImageDraw.Draw(im); k = ease_out(clamp((T - w("180") + 0.3) / 0.8))
    if k > 0:
        d.line([70, 900, 70 + 940 * k, 900], fill=HL, width=10)
        for x in (70, 70 + 940 * k): d.line([x, 860, x, 940], fill=HL, width=8)
    counter(im, T, w("180") - 0.2, 180, br, 540, 520, 170, 0.8, suffix=" km")
    pose(im, "choque", 900, 1420, 200, T, shake=2)
    heat_haze(im, T, 950, 1350, 4)

def objeto_minuto1(im, T, t0):               # OBJETO: MINUTO 1 tremendo
    im.alpha_composite(nebula(34, [(0, (10, 10, 20)), (1, (90, 60, 40))]))
    panel2(im, T, t0, ["MINUTO", "1"], 540 + 10 * math.sin(T * 40), 760 + 8 * math.cos(T * 37), (255, 200, 60))
    pose(im, "nervoso", 540, 1250, 300, T, shake=6)

def aberto_terremoto(im, T, t0):             # ABERTO: a terra treme, prédios balançando
    im.alpha_composite(sky((30, 20, 50), (200, 110, 80)))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    skyline(d, 1300, (30, 20, 40), 0.4, seed=5)
    lay = lay.rotate(2.5 * math.sin(T * 18), resample=Image.BICUBIC, center=(540, 1300))
    im.alpha_composite(lay, (int(12 * math.sin(T * 33)), 0))
    d = ImageDraw.Draw(im); k = ease_out(clamp((T - t0) / 1.4))
    pts = [(540, 1300)]
    for j in range(1, 9): pts.append((540 + 60 * (-1) ** j + j * 10, 1300 + j * 70 * k))
    d.line(pts, fill=(10, 5, 10), width=14)
    debris(im, T, 6, 0.6, seed=9, size=(14, 36))
    pose(im, "nervoso", 330, 1060, 340, T, shake=9)

def objeto_sismografo(im, T, t0):            # OBJETO: o sismógrafo sai da escala
    im.alpha_composite(sky((20, 20, 30), (60, 60, 80)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([80, 520, 1000, 1180], 30, fill=(245, 240, 225), outline=(90, 90, 110), width=8)
    for y in range(560, 1160, 60): d.line([100, y, 980, y], fill=(200, 190, 170), width=2)
    k = clamp((T - t0) / 1.6); pts = []
    for x in range(100, int(100 + 880 * k), 6):
        t = (x - 100) / 880; amp = 20 + 520 * t ** 2
        pts.append((x, 850 + amp * math.sin(x * 0.21 + T * 4) * random.Random(x).uniform(0.5, 1)))
    if len(pts) > 1: d.line(pts, fill=(200, 30, 30), width=5)
    if k > 0.7 and math.sin(T * 12) > -0.3: txt(im, "FORA DA ESCALA!", 540, 430, 80, (255, 90, 80))
    pose(im, "choque", 860, 1320, 260, T, shake=4)

def close_cai(im, T, t0):                    # CLOSE: você cai sentado
    im.alpha_composite(sky((50, 25, 50), (200, 110, 80)))
    k = ease_out_back(clamp((T - t0) / 0.6))
    pose(im, "nervoso", 540, 1150 + 120 * k, 1400, T, rot=-14 * k, shake=5)
    drops(im, T, 780, 800, 5)

def objeto_hora1(im, T, t0):                 # OBJETO: HORA 1
    im.alpha_composite(nebula(40, [(0, (20, 5, 5)), (1, (160, 50, 20))]))
    digital_clock(im, T, t0 - 0.2, 60, 540, 760, (255, 140, 60))
    txt(im, "HORA 1", 540, 1130, 110, HL)
    pose(im, "curioso", 880, 1320, 220, T)

def aberto_chuva(im, T, t0):                 # ABERTO: chuva de fogo, você corre
    im.alpha_composite(sky((60, 10, 10), (255, 110, 40)))
    rnd = random.Random(4)
    for j in range(22):
        x0 = rnd.uniform(-100, W + 300); v = rnd.uniform(500, 900); ph = rnd.uniform(0, 3000)
        y = (ph + T * v) % 1700 - 200; x = x0 - (y + 200) * 0.55
        fireball(im, x, y, rnd.choice([22, 30, 40]), T)
    d = ImageDraw.Draw(im); skyline(d, 1330, (30, 10, 15), 0.2, seed=11)
    for j in range(5): paste_c(im, rad(120, (255, 120, 30), 0.6, 1.5), 140 + j * 210, 1320 + 10 * math.sin(T * 6 + j))
    x = 900 - 520 * clamp((T - t0) / 3.2)
    pose(im, "nervoso", x, 1180 - 30 * abs(math.sin(T * 9)), 300, T, rot=8 * math.sin(T * 9))

def aberto_onda(im, T, t0):                  # ABERTO: onda gigante quebrando no litoral
    im.alpha_composite(sky((50, 70, 130), (190, 180, 200)))
    k = ease(clamp((T - t0) / 2.8))
    big_wave(im, T, 180 + 220 * k, 380 + 420 * k, y0=1250)
    d = ImageDraw.Draw(im)
    d.polygon([(560, H), (760, 1300), (W, 1240), (W, H)], fill=(225, 195, 140))
    paste_c(im, palm(520, 3), 960, 1050)
    pose(im, "choque", 830, 1250, 230, T, shake=3)

def objeto_semana1(im, T, t0):               # OBJETO: calendário SEMANA 1
    im.alpha_composite(nebula(46, [(0, (10, 10, 15)), (1, (70, 65, 70))]))
    e = ease_out_back(clamp((T - t0) / 0.45))
    lay = Image.new("RGBA", (700, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 699, 619], 40, fill=(250, 250, 245))
    d.rounded_rectangle([0, 0, 699, 170], 40, fill=(220, 60, 60)); d.rectangle([0, 120, 699, 170], fill=(220, 60, 60))
    d.text((350, 90), "SEMANA", font=font(90), fill=(255, 255, 255), anchor="mm")
    d.text((350, 400), "1", font=font(300), fill=(30, 20, 40), anchor="mm")
    paste_c(im, lay.rotate(3 * math.sin(T * 1.5), resample=Image.BICUBIC, expand=True), 540, 800, clamp((T - t0) * 4), max(0.05, e))
    pose(im, "curioso", 860, 1300, 240, T)

def aberto_poeira(im, T, t0):                # ABERTO: poeira e fuligem tapam o céu
    k = ease(clamp((T - t0) / 2.4))
    im.alpha_composite(sky((60, 90, 150), (180, 170, 160)))
    paste_c(im, rad(220, (255, 240, 180), 0.9 * (1 - k) + 0.05, 1.4), 760, 500)
    ImageDraw.Draw(im).ellipse([700, 440, 820, 560], fill=(255, 245, 200, int(255 * (1 - k * 0.9))))
    dl = dust_layer(2); off = int((T * 60) % 400)
    lay = dl.crop((off, 0, off + W, H)); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (0.3 + 0.7 * k))))
    im.alpha_composite(lay)
    im.alpha_composite(Image.new("RGBA", im.size, (20, 18, 20, int(150 * k))))
    d = ImageDraw.Draw(im); skyline(d, 1330, (20, 18, 22), 0.6 * k, seed=13)
    pose(im, "curioso", 300, 1180, 320, T, rot=-6)

def close_noite(im, T, t0):                  # CLOSE: meio-dia parecendo noite
    im.alpha_composite(sky((8, 8, 14), (40, 36, 40)))
    digital_clock(im, T, t0 - 0.3, 12, 540, 420, (120, 200, 255))
    pose(im, "choque", 540, 1300, 1400, T)

def bit_inverno(im, T, t0):                  # BIT: inverno de impacto
    im.alpha_composite(dusk((30, 35, 60), (120, 130, 160), snow=True))
    im.alpha_composite(Image.new("RGBA", im.size, (20, 20, 40, 90)))
    rnd = random.Random(6); d = ImageDraw.Draw(im)
    for j in range(60):
        x = (rnd.uniform(0, W) + 30 * math.sin(T + j)) % W; y = (rnd.uniform(0, H) + T * rnd.uniform(60, 140)) % H
        r = rnd.choice([3, 4, 6]); d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 245, 255, 210))
    pose(im, "nervoso", 300, 720, 320, T, shake=3)
    explica(im, T, t0 + 0.1, "INVERNO DE IMPACTO", "a poeira tapa o Sol e o planeta esfria", dur=w("planeta") - t0 - 0.3)

def objeto_termometro(im, T, t0):            # OBJETO: o planeta esfriando
    im.alpha_composite(nebula(52))
    paste_c(im, atmosphere(), 430, 900, 1, 0.75); paste_c(im, earth(), 430, 900, 1, 0.75)
    k = ease(clamp((T - t0) / 1.4))
    paste_c(im, rad(340, (230, 240, 255), 0.6 * k, 1.2), 430, 900)
    gauge(im, T, 0.15 + 0.75 * k, "TEMPERATURA", "", x=920, y0=480, y1=1300, col=(120, 200, 255))
    txt(im, "ESFRIA", 430, 420, 110, (150, 210, 255))
    bpose(im, "alerta", 760, 1320, 220, T)

def objeto_planta(im, T, t0):                # OBJETO: as plantas param de crescer
    im.alpha_composite(sky((40, 38, 45), (90, 85, 80)))
    k = ease(clamp((T - t0) / 1.6))
    paste_c(im, plant_hd(k, T, 1.6), 540, 1000)
    pose(im, "nervoso", 220, 520, 260, T)
    bpose(im, "pensando", 860, 520, 240, T)

def close_feliz(im, T, t0):                  # CLOSE: a boa notícia
    im.alpha_composite(dusk((60, 20, 110), (255, 170, 110), snow=False))
    pose(im, "feliz", 540, 1280, 1450, T)
    for j in range(5): sparkle(im, 200 + j * 170, 420 + 60 * math.sin(j + T * 2), T, j)

def aberto_dino(im, T, t0):                  # ABERTO: os dinossauros, há 66 milhões de anos
    im.alpha_composite(sky((90, 60, 50), (255, 190, 120)))
    paste_c(im, rad(260, (255, 230, 170), 0.9, 1.3), 300, 560)
    d = ImageDraw.Draw(im)
    vx = 820; d.polygon([(vx - 320, 1120), (vx - 60, 760), (vx + 60, 760), (vx + 320, 1120)], fill=(95, 60, 55))
    for j in range(7):                                           # fumaça do vulcão ao fundo
        ph = (T * 0.2 + j / 7) % 1; g = glow(70 + 120 * ph, (70, 55, 60), 0.5 * (1 - ph), 1.2)
        paste_at(im, g, vx - g.width / 2 + 90 * ph, 740 - 520 * ph - g.height / 2)
    d = ImageDraw.Draw(im)
    for y, c in ((1120, (80, 55, 45)), (1180, (60, 42, 36))):
        pts = [(0, H)] + [(xx, y - 40 * math.sin(xx / 170 + y)) for xx in range(0, W + 41, 40)] + [(W, H)]
        d.polygon(pts, fill=c)
    paste_c(im, palm(620, 1), 120, 920); paste_c(im, palm(520, 2), 980, 980)
    paste_c(im, sauropod(820), 560 + 25 * math.sin(T * 0.8), 960)
    pose(im, "curioso", 230, 1330, 240, T)
    kk = clamp((T - w("dinossauros")) / 0.35)
    if kk > 0: pill(im, "66 milhões de anos atrás", 540, 430, "w", kk, 48)

def objeto_100mi(im, T, t0):                 # OBJETO: uma vez a cada 100 milhões de anos
    im.alpha_composite(nebula(58))
    counter(im, T, t0 + 0.05, 100, br, 540, 640, 260, 0.9)
    panel2(im, T, t0 + 0.3, ["MILHÕES", "DE ANOS"], 540, 1000, HL, 300)
    pose(im, "rindo", 540, 1320, 280, T)

def aberto_nasa(im, T, t0):                  # ABERTO: observatório vigiando o céu
    im.alpha_composite(nebula(61))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 1250), (400, 1120), (800, 1180), (W, 1100), (W, H), (0, H)], fill=(25, 20, 40))
    d.rectangle([380, 1000, 700, 1180], fill=(200, 205, 220)); d.pieslice([380, 860, 700, 1140], 180, 360, fill=(220, 225, 240))
    ang = -50 + 15 * math.sin(T * 0.8)
    x1, y1 = 540 + 260 * math.cos(math.radians(ang)), 940 + 260 * math.sin(math.radians(ang))
    d.line([540, 950, x1, y1], fill=(90, 90, 110), width=50)
    d.polygon([(540, 950), (x1 + 200 * math.cos(math.radians(ang - 8)) * 3, y1 + 200 * math.sin(math.radians(ang - 8)) * 3),
               (x1 + 200 * math.cos(math.radians(ang + 8)) * 3, y1 + 200 * math.sin(math.radians(ang + 8)) * 3)], fill=(120, 220, 255, 40))
    rnd = random.Random(2)
    for j in range(5):
        x, y = rnd.uniform(150, 950), rnd.uniform(300, 750)
        kk = clamp((T - t0 - 0.3 * j) / 0.3)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(200, 190, 180))
        if kk > 0: d.ellipse([x - 40, y - 40, x + 40, y + 40], outline=(90, 255, 140, int(255 * kk)), width=5)
    pose(im, "feliz", 860, 1300, 240, T)

def objeto_radar(im, T, t0):                 # OBJETO: radar com os asteroides grandes vigiados
    im.alpha_composite(sky((5, 20, 15), (5, 40, 25)))
    d = ImageDraw.Draw(im); cx, cy, R = 540, 820, 430
    for r in (R, R * 0.66, R * 0.33): d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 200, 110), width=4)
    d.line([cx - R, cy, cx + R, cy], fill=(40, 150, 80), width=2); d.line([cx, cy - R, cx, cy + R], fill=(40, 150, 80), width=2)
    a = T * 2.4
    for k in range(18):
        aa = a - k * 0.035; d.line([cx, cy, cx + R * math.cos(aa), cy + R * math.sin(aa)], fill=(90, 255, 140, int(200 * (1 - k / 18))), width=6)
    rnd = random.Random(8)
    for j in range(9):
        r, an = rnd.uniform(80, 400), rnd.uniform(0, 6.28)
        x, y = cx + r * math.cos(an), cy + r * math.sin(an)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(180, 255, 200))
        if clamp((T - t0 - 0.12 * j) / 0.2) > 0: d.line([x - 22, y - 30, x - 8, y - 16, x + 22, y - 50], fill=HL, width=6)
    txt(im, "QUASE TODOS ACHADOS", 540, 300, 70, (120, 255, 160))
    pose(im, "feliz", 870, 1330, 220, T)

def bit_dart(im, T, t0):                     # BIT: a nave DART indo até o asteroide
    im.alpha_composite(nebula(70))
    k = ease(clamp((T - t0) / 3.0))
    paste_c(im, cold_rock(110).rotate(T * 10, resample=Image.BICUBIC), 780, 430)
    x, y = lerp(330, 620, k), lerp(740, 520, k)
    paste_c(im, glow(60, (120, 200, 255), 0.7, 1.5), x - 90, y + 55)
    paste_c(im, dart_ship(0.75).rotate(-25, resample=Image.BICUBIC, expand=True), x, y)
    pose(im, "curioso", 200, 470, 240, T)
    explica(im, T, t0 + 0.2, "DART", "nave da NASA feita para empurrar asteroides", dur=w("bateu") - t0 - 0.4)

def aberto_dart_bate(im, T, t0):             # ABERTO: a batida e o caminho que muda
    im.alpha_composite(nebula(74))
    d = ImageDraw.Draw(im); hit = w("bateu") + 0.2
    if T < hit:
        x = lerp(200, 500, clamp((T - t0) / max(0.1, hit - t0))); paste_c(im, dart_ship(0.55).rotate(-15, resample=Image.BICUBIC, expand=True), x, 700 - (x - 200) * 0.2)
    k = clamp((T - hit) / 2.5)
    for j in range(0, 30):
        t = j / 30; x0 = 560 + 520 * t; y0a = 640 - 140 * t; y0b = 640 - 140 * t - 260 * t ** 2 * k
        if j % 2 == 0:
            d.line([x0, y0a, x0 + 10, y0a - 3], fill=(255, 90, 80, 150), width=6)
            if k > 0: d.line([x0, y0b, x0 + 10, y0b - 6], fill=(90, 255, 140), width=8)
    ax, ay = 560 + 120 * k, 640 - 30 * k
    paste_c(im, cold_rock(110).rotate(T * 10, resample=Image.BICUBIC), ax, ay)
    if 0 <= T - hit < 0.6: paste_c(im, rad(260, (255, 250, 220), 1.0 - (T - hit) / 0.6, 1.2), 520, 620)
    if T > hit: debris(im, T - hit, 6, 0.3, seed=21, blur=False, size=(8, 20), xs=(420, 620))
    bpose(im, "feliz", 760, 1200, 300, T)
    pose(im, "feliz", 330, 1200, 300, T)
    kk = clamp((T - w("caminho") + 0.2) / 0.3)
    if kk > 0: pill(im, "caminho desviado", 760, 360, "g", kk, 46)

def close_comemora(im, T, t0):               # CLOSE: os dois comemoram (funcionou!)
    im.alpha_composite(dusk((40, 20, 100), (255, 150, 120), snow=False))
    pose(im, "rindo", 430, 1260, 1150, T)
    bpose(im, "feliz", 860, 1150, 420, T, rot=-10)
    for j in range(5): sparkle(im, 160 + j * 190, 380 + 60 * math.sin(j + T * 2), T, j)

def final(im, T, t0):                        # fundo do cartão final
    im.alpha_composite(nebula(80))
    meteor(im, 880, 300, 50, T, ang=40)
    paste_c(im, atmosphere(), 540, 1900, 1, 1.4); paste_c(im, earth(), 540, 1900, 1, 1.4)

SHOTS = [(HOOK_END, objeto_contagem), (w("70") - 0.15, aberto_meteoro), (w("e"), aberto_ceu),
         (w("Rocha", 1), bit_asteroide), (w("Quando"), bit_meteoro),
         (w("Segundo"), objeto_segundo0), (w("impacto"), aberto_impacto), (w("um"), objeto_bombas), (w("cratera"), aberto_cratera),
         (w("Minuto"), objeto_minuto1), (w("terra"), aberto_terremoto), (w("terremoto"), objeto_sismografo), (w("Você"), close_cai),
         (w("Hora"), objeto_hora1), (w("rocha", 2), aberto_chuva), (w("ondas"), aberto_onda),
         (w("Semana"), objeto_semana1), (w("poeira"), aberto_poeira), (w("Ao"), close_noite),
         (w("Isso"), bit_inverno), (w("planeta"), objeto_termometro), (w("plantas"), objeto_planta),
         (tw(find_word("boa") - 1), close_feliz), (w("rochas"), aberto_dino), (w("100"), objeto_100mi), (tw(find_word("NASA") - 2), aberto_nasa), (w("todos"), objeto_radar),
         (w("2022") - 0.2, bit_dart), (w("bateu"), aberto_dart_bate), (w("Funcionou"), close_comemora), (w("Qual"), final)]
frame = make_film(SHOTS, None, HOOK=("E SE UM METEORO", "ATINGISSE A TERRA?"), art=cena)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (360 * cols, 640 * rows))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), ((j % cols) * 360, (j // cols) * 640))
        sh.save(sys.argv[0].replace("scenes.py", "") + "test.png")
    elif sys.argv[1] == "render": render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio": print(film_soundtrack(frame))
    elif sys.argv[1] == "thumb": print(thumb("E SE UM METEORO ATINGISSE A TERRA?", "capa.png", art=cena))
    elif sys.argv[1] == "shots": print([round(s, 2) for s, _ in SHOTS])
