# "E se todos os AVIÕES parassem de voar?" — 04/12 — pedido do @itsareprime — abertura "URGENTE" + "3 coisas" com loop
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *
from art import airliner_hd, contrail, glow, paste_at, ss, tube, curve, shade_mask, _edge_dark, rock_hd

def r10(v): return int(round(v / 10) * 10)
def pose(im, expr, x, y, size, T, **k): mascot_pose(im, expr, x, y, r10(size), T, **k)
def bpose(im, expr, x, y, size, T, **k): bit_pose(im, expr, x, y, r10(size), T, **k)
def txt(im, s, x, y, sz, col=(255, 255, 255), stroke=9):
    ImageDraw.Draw(im).text((x, y), s, font=font(sz), fill=col, anchor="mm", stroke_width=stroke, stroke_fill=(10, 5, 20))
def plane(im, x, y, w, rot=0.0, flip=False, lights=False, alpha=1.0):
    spr = airliner_hd(r10(w), flip, lights)
    if abs(rot) > 0.3: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_c(im, spr, x, y, alpha)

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

DUSK = ((40, 20, 90), (240, 130, 150))      # céu roxo do canal ao entardecer
NIGHT = ((10, 8, 35), (70, 40, 110))
DAY = ((90, 120, 210), (210, 170, 230))

_CL = {}
def clouds(seed=1, n=7, col=(255, 255, 255), a=170):
    """nuvens fofas (círculos em 3x, borradas) — camada em cache."""
    key = (seed, n, col, a)
    if key in _CL: return _CL[key]
    rnd = random.Random(seed)
    def draw(d, lay, k):
        for i in range(n):
            cx, cy, s = rnd.uniform(-100, W + 100), rnd.uniform(200, 1100), rnd.uniform(0.6, 1.4)
            for j in range(7):
                r = rnd.uniform(50, 110) * s; ex = cx + rnd.uniform(-130, 130) * s; ey = cy + rnd.uniform(-30, 20) * s
                d.ellipse([(ex - r) * k, (ey - r * 0.75) * k, (ex + r) * k, (ey + r * 0.75) * k], fill=col + (a,))
    lay = ss(W + 400, H, draw, 1).filter(ImageFilter.GaussianBlur(3)); _CL[key] = lay; return lay
def sky_clouds(im, T, top, bot, seed=1, speed=20):
    im.alpha_composite(sky(top, bot))
    c = clouds(seed); off = int((T * speed) % 400)
    im.alpha_composite(c.crop((off, 0, off + W, H)))

def runway(im, y=1250, night=False):
    d = ImageDraw.Draw(im)
    d.rectangle([0, y, W, H], fill=(40, 45, 55) if not night else (20, 22, 30))
    d.polygon([(380, y), (700, y), (1180, H), (-100, H)], fill=(70, 72, 82) if not night else (35, 36, 46))
    for i in range(8):
        t0, t1 = i / 8, i / 8 + 0.05
        def P(t, s): return (540 + s * (160 + 480 * t), y + (H - y) * t)
        d.polygon([P(t0, -0.03), P(t0, 0.03), P(t1, 0.03), P(t1, -0.03)], fill=(240, 240, 240))
    if night:
        for i in range(12):
            t = i / 12
            for s in (-1, 1):
                x, yy = 540 + s * (160 + 480 * t) * 1.02, y + (H - y) * t
                paste_c(im, rad(int(10 + 18 * t), (255, 210, 120), 0.9, 1.5), x, yy)

def phone(im, x, y, s, T, t0, buzz=True):
    """celular com o alerta URGENTE."""
    lay = Image.new("RGBA", (int(420 * s), int(820 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, lay.width - 1, lay.height - 1], int(60 * s), fill=(25, 25, 35), outline=(90, 90, 110), width=int(8 * s))
    d.rounded_rectangle([int(20 * s), int(30 * s), lay.width - int(20 * s), lay.height - int(30 * s)], int(40 * s), fill=(30, 20, 60))
    k = clamp((T - t0) / 0.3)
    if k > 0:
        d.rounded_rectangle([int(40 * s), int(160 * s), lay.width - int(40 * s), int(500 * s)], int(30 * s), fill=(240, 60, 70))
        d.text((lay.width / 2, 230 * s), "URGENTE", font=font(int(62 * s)), fill=(255, 255, 255), anchor="mm")
        d.text((lay.width / 2, 320 * s), "Todos os aviões", font=font(int(36 * s)), fill=(255, 255, 255), anchor="mm")
        d.text((lay.width / 2, 365 * s), "devem pousar", font=font(int(36 * s)), fill=(255, 255, 255), anchor="mm")
        d.text((lay.width / 2, 430 * s), "AGORA.", font=font(int(46 * s)), fill=(255, 230, 120), anchor="mm")
    sh = 10 * s * math.sin(T * 70) * (1 if buzz and (T % 0.8) < 0.35 else 0)
    paste_c(im, rad(int(300 * s), (255, 80, 90), 0.4 * k, 1.5), x, y)
    paste_c(im, lay.rotate(-6 + 2 * math.sin(T * 2), resample=Image.BICUBIC, expand=True), x + sh, y)
    if buzz and (T % 0.8) < 0.35:
        for sg in (-1, 1):
            for j in range(2):
                ImageDraw.Draw(im).arc([x + sg * (240 + 30 * j) * s - 40 * s, y - 120 * s, x + sg * (240 + 30 * j) * s + 40 * s, y + 120 * s], -60 if sg > 0 else 120, 60 if sg > 0 else 240, fill=(255, 230, 120), width=int(8 * s))

def board(im, T, t0, x=540, y=700):
    """painel de partidas com tudo virando CANCELADO."""
    rows = [("LONDRES", "14:05"), ("TÓQUIO", "14:20"), ("NOVA YORK", "14:35"), ("LISBOA", "15:00"), ("DUBAI", "15:10")]
    lay = Image.new("RGBA", (960, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 959, 619], 30, fill=(15, 15, 25), outline=(80, 80, 100), width=6)
    d.text((40, 60), "PARTIDAS", font=font(56), fill=(255, 210, 40), anchor="lm")
    for i, (c, h) in enumerate(rows):
        yy = 150 + i * 92
        d.text((40, yy), h, font=font(46), fill=(220, 220, 230), anchor="lm")
        d.text((210, yy), c, font=font(46), fill=(220, 220, 230), anchor="lm")
        k = clamp((T - t0 - 0.25 * i) / 0.2)
        d.text((920, yy), "CANCELADO" if k > 0.5 else "NO HORÁRIO", font=font(40), fill=(255, 70, 70) if k > 0.5 else (90, 230, 120), anchor="rm")
    paste_c(im, lay, x, y)

_SHIP = {}
def ship(im, x, y, s=1.0):
    """navio cargueiro: casco com sombra, contêineres coloridos e ponte de comando."""
    key = round(s, 2)
    if key not in _SHIP:
        def hull(d, lay, k):
            S = s * k
            d.polygon([(10 * S, 120 * S), (590 * S, 120 * S), (540 * S, 230 * S), (60 * S, 230 * S)], fill=(255, 255, 255, 255))
        m = ss(int(600 * s), int(240 * s), hull).getchannel("A")
        spr = shade_mask(m, (60, 70, 90), (25, 30, 45), seed=8, tex=0.2)
        d = ImageDraw.Draw(spr)
        d.rectangle([12 * s, 196 * s, 588 * s, 230 * s], fill=(170, 40, 45))                   # faixa vermelha da linha d'água
        cols = [(230, 120, 40), (40, 120, 200), (200, 60, 70), (70, 170, 110), (230, 190, 60)]
        rnd = random.Random(3)
        for row in range(2):
            for i in range(7):
                c = rnd.choice(cols); x0 = (40 + i * 44) * s; y0 = (78 - row * 40) * s
                d.rounded_rectangle([x0, y0, x0 + 40 * s, y0 + 38 * s], int(4 * s), fill=c, outline=tuple(v // 2 for v in c), width=max(1, int(2 * s)))
        d.rectangle([400 * s, 20 * s, 520 * s, 120 * s], fill=(240, 240, 245), outline=(120, 120, 130), width=max(1, int(3 * s)))
        for i in range(4): d.rectangle([(410 + i * 27) * s, 40 * s, (428 + i * 27) * s, 58 * s], fill=(50, 70, 100))
        d.rectangle([470 * s, -10 * s, 490 * s, 22 * s], fill=(200, 60, 60))
        spr.alpha_composite(_edge_dark(m, 3, (15, 15, 25)))
        _SHIP[key] = spr
    paste_c(im, _SHIP[key], x, y)

def ocean(im, y, T, col=(30, 70, 140)):
    d = ImageDraw.Draw(im); d.rectangle([0, y, W, H], fill=col)
    for j in range(14):
        yy = y + 30 + j * 50
        pts = [(xx, yy + 8 * math.sin(xx / 60 + T * 2 + j)) for xx in range(0, W + 1, 20)]
        d.line(pts, fill=(120, 170, 220), width=4)

def pie(im, T, t0, x=540, y=760, r=300):
    k = ease_out(clamp((T - t0) / 0.8))
    d = ImageDraw.Draw(im)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 60, 110), outline=(255, 255, 255), width=8)
    d.pieslice([x - r, y - r, x + r, y + r], -90, -90 + 120 * k, fill=(255, 210, 40), outline=(255, 255, 255), width=8)
    plane(im, x + r * 0.45, y - r * 0.4, 230, rot=20)

def med_box(d, x, y, s, col=(240, 240, 245)):
    d.rounded_rectangle([x - 70 * s, y - 50 * s, x + 70 * s, y + 50 * s], int(10 * s), fill=col, outline=(120, 120, 140), width=int(4 * s))
    d.rectangle([x - 12 * s, y - 32 * s, x + 12 * s, y + 32 * s], fill=(230, 50, 60)); d.rectangle([x - 32 * s, y - 12 * s, x + 32 * s, y + 12 * s], fill=(230, 50, 60))

_VOL = {}
def volcano_spr():
    if "v" in _VOL: return _VOL["v"]
    def draw(d, lay, k):
        pts = curve((0, 600 * k), (330 * k, 420 * k), (430 * k, 40 * k), 30) + curve((560 * k, 40 * k), (660 * k, 420 * k), (1000 * k, 600 * k), 30)
        d.polygon(pts + [(1000 * k, 620 * k), (0, 620 * k)], fill=(255, 255, 255, 255))
    m = ss(1000, 620, draw).getchannel("A")
    spr = shade_mask(m, (90, 75, 70), (45, 40, 40), seed=12, tex=0.45)
    d = ImageDraw.Draw(spr)
    d.ellipse([440, 20, 550, 70], fill=(255, 120, 40))                                        # boca com brasa
    spr.alpha_composite(_edge_dark(m, 4, (20, 15, 15)))
    _VOL["v"] = spr; return spr

def volcano_scene(im, T, t0):
    im.alpha_composite(sky((120, 140, 190), (220, 190, 200)))
    paste_c(im, glow(160, (255, 140, 60), 0.7, 1.5), 540, 650)
    for j in range(16):                                                   # coluna de cinzas subindo e se espalhando
        ph = (T * 0.22 + j / 16) % 1
        g = glow(140 + 320 * ph, (70, 65, 70), 0.9 * (1 - ph * 0.5), 1.1)
        paste_at(im, g, 540 + 260 * ph * math.sin(j * 2.1) + 220 * ph - g.width / 2, 660 - 560 * ph - g.height / 2)
    paste_c(im, volcano_spr(), 540, 960)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1250, W, H], fill=(55, 70, 55))

# ---------- CAPA / ABERTURA ----------
def cena(im, T=0.4):
    sky_clouds(im, T, DUSK[0], DUSK[1], seed=3, speed=0)
    for j, (x, y, w, rt) in enumerate(((220, 330, 260, -6), (840, 420, 220, 5), (520, 230, 180, -3))):
        contrail(im, x - w * 0.45, y + 10, x - w * 0.45 - 500, y + 60 + 30 * j, 0.8, 10)
        plane(im, x, y, w, rot=rt)
    phone(im, 720, 1120, 0.9, T, -1, buzz=True)
    pose(im, "choque", 300, 1280, 520, T, rot=-6, shake=0, breathe=False)
    bpose(im, "alerta", 900, 760, 220, T, rot=8)

# ---------- planos ----------
def abre_alerta(im, T, t0):                  # ABERTO: o céu cheio de aviões e o celular apitando (igual ao final: loop)
    sky_clouds(im, T, DUSK[0], DUSK[1], seed=3, speed=15)
    for j, (x, y, w, rt, v) in enumerate(((220, 330, 260, -6, 60), (840, 420, 220, 5, -40), (520, 230, 180, -3, 30))):
        xx = x + v * (T - t0)
        contrail(im, xx - w * 0.45, y + 10, xx - w * 0.45 - 500, y + 60 + 30 * j, 0.8, 10, T)
        plane(im, xx, y, w, rot=rt)
    phone(im, 720, 1120, 0.9, T, t0 - 1)
    pose(im, "choque", 300, 1280, 520, T, rot=-6, shake=3)

def objeto_10mil(im, T, t0):                 # OBJETO: a Terra com milhares de aviões em volta
    im.alpha_composite(sky(NIGHT[0], NIGHT[1]))
    paste_c(im, atmosphere(380), 540, 900); paste_c(im, earth(380), 540, 900)
    rnd = random.Random(4); d = ImageDraw.Draw(im)
    k = clamp((T - t0) / 0.8)
    for i in range(int(260 * k)):
        a = rnd.uniform(0, 6.28) + T * rnd.uniform(0.05, 0.15); r = rnd.uniform(380, 470)
        x, y = 540 + r * math.cos(a), 900 + r * math.sin(a) * 0.95
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 230, 120))
    counter(im, T, t0, 10000, br, 540, 330, 170, 0.8, suffix="")
    txt(im, "AVIÕES NO AR", 540, 470, 70, HL)

def aberto_pousar(im, T, t0):                # ABERTO: todos descendo para a pista, em fila
    im.alpha_composite(sky(DUSK[0], DUSK[1]))
    paste_c(im, rad(300, (255, 200, 150), 0.6, 1.4), 540, 1100)
    runway(im, 1180, night=True)
    k = clamp((T - t0) / 2.2)
    for j in range(5):
        t = clamp(k * 1.3 - j * 0.18)
        x = 1300 - 760 * t + j * 140; y = 300 + j * 150 + 760 * t
        plane(im, x, y, 620 - j * 90, rot=10, flip=True, lights=True)

def close_sempre(im, T, t0):                 # CLOSE: para sempre
    im.alpha_composite(sky(NIGHT[0], NIGHT[1]))
    pose(im, "choque", 540, 1250, 1350, T, shake=4)

def pedido_prime(im, T, t0):                 # O Bit apresenta o pedido, com o print do comentário
    sky_clouds(im, T, DAY[0], DAY[1], seed=5, speed=25)
    plane(im, 330 + 40 * (T - t0), 1250, 420, rot=-4)
    bpose(im, "feliz", 820, 1230, 340, T, rot=-6)
    comentario(im, T, t0 + 0.15, "print_comentario.png", dur=SC[2] - t0 - 0.5, width=700, y=700)
    pedido(im, T, t0, "@itsareprime", dur=SC[2] - t0 - 0.2, y=330)

def objeto_coisa(im, T, t0, n, col):         # OBJETO: COISA 1 / 2
    im.alpha_composite(sky(DUSK[0], DUSK[1]))
    big_panel(im, T, t0, ["COISA", str(n)], 540, 760, col)

def aberto_painel(im, T, t0):                # ABERTO: o painel de partidas virando CANCELADO e você preso
    im.alpha_composite(sky((50, 40, 80), (110, 80, 140)))
    d = ImageDraw.Draw(im)
    for i in range(6): d.rectangle([60 + i * 170, 120, 180 + i * 170, 1180], fill=(80, 70, 120))   # janelões do aeroporto
    d.rectangle([0, 1180, W, H], fill=(150, 140, 160))
    board(im, T, t0, 540, 620)
    pose(im, "nervoso", 330, 1300, 420, T, shake=2)
    d = ImageDraw.Draw(im); d.rounded_rectangle([600, 1230, 760, 1430], 20, fill=(200, 80, 90), outline=(120, 40, 50), width=6)  # mala
    d.rectangle([660, 1190, 700, 1232], outline=(80, 80, 90), width=8)

def aberto_navio(im, T, t0):                 # ABERTO: atravessar o oceano de navio: semanas
    im.alpha_composite(sky((80, 110, 190), (230, 190, 220)))
    ocean(im, 1050, T)
    ship(im, 200 + 40 * (T - t0), 1000, 1.2)
    kk = clamp((T - wt(2, "semanas")) / 0.3)
    if kk > 0: txt(im, "SEMANAS", 540, 420, int(140 * (0.8 + 0.2 * ease_out_back(kk))), HL)
    pose(im, "nervoso", 860, 1350, 260, T)

def objeto_terco(im, T, t0):                 # OBJETO: um terço do valor de tudo que o mundo vende voa
    im.alpha_composite(sky((30, 20, 60), (90, 50, 110)))
    pie(im, T, t0, 540, 820, 300)
    txt(im, "1/3", 540, 380, 160, HL)
    txt(im, "do valor do comércio", 540, 1240, 54)

def aberto_remedios(im, T, t0):              # ABERTO: remédios e peças parados no caminho
    im.alpha_composite(sky(DUSK[0], DUSK[1]))
    runway(im, 1150)
    plane(im, 620, 990, 760, flip=True)
    d = ImageDraw.Draw(im)
    for i in range(6):
        k = ease_out_back(clamp((T - t0 - 0.1 * i) / 0.4))
        if k > 0.05: med_box(d, 200 + (i % 3) * 170, 1320 - (i // 3) * 110, 1.0 * k)
    if (T - t0) > 0.6:
        d.line([140, 1180, 940, 1460], fill=(240, 50, 60), width=26); d.line([940, 1180, 140, 1460], fill=(240, 50, 60), width=26)
    pose(im, "nervoso", 900, 1390, 240, T)

def bit_trilhas(im, T, t0):                  # BIT: coisa 3 — as trilhas brancas somem (vapor congelado)
    sky_clouds(im, T, (60, 110, 210), (190, 170, 230), seed=8, speed=10)
    k = clamp((T - wt(4, "somem")) / 1.2)
    for j, (y, x0) in enumerate(((420, 1200), (620, -150), (820, 1200))):
        contrail(im, x0 if x0 > 0 else 900, y, x0 if x0 < 0 else 100, y + 80, 1 - k, 16, T)
    plane(im, 760 - 120 * (T - t0), 300, 300, rot=-3, alpha=1 - 0.6 * k)
    pose(im, "curioso", 250, 620, 240, T)

def bit_vapor(im, T, t0):                    # BIT: de perto — o vapor quente do motor congelando atrás do avião
    im.alpha_composite(sky((50, 100, 200), (170, 160, 230)))
    x = 700 + 30 * math.sin(T)
    contrail(im, x - 200, 860, -300, 960, 1.0, 26, T)
    contrail(im, x - 520, 900, -400, 1000, 0.8, 20, T)
    plane(im, x, 760, 1300, rot=-2)
    explica(im, T, t0 + 0.05, "TRILHA BRANCA", "vapor d'água do motor que congela no ar frio", x=300, y=1300, size=320, dur=SC[5] - t0 - 0.3)

def close_alivio(im, T, t0):                 # CLOSE: a boa notícia
    im.alpha_composite(dusk((60, 20, 110), (255, 170, 110), snow=False))
    pose(im, "feliz", 540, 1280, 1400, T)
    for j in range(5): sparkle(im, 200 + j * 170, 420 + 60 * math.sin(j + T * 2), T, j)

def aberto_vulcao(im, T, t0):                # ABERTO: o vulcão da Islândia em 2010 e a nuvem de cinzas
    volcano_scene(im, T, t0)
    kk = clamp((T - wt(5, "Islândia")) / 0.35)
    if kk > 0: pill(im, "Islândia, 2010", 540, 380, "w", kk, 50)
    plane(im, 800, 1180, 260, flip=True)

def objeto_100mil(im, T, t0):                # OBJETO: 100 mil voos cancelados em 6 dias
    im.alpha_composite(sky((40, 20, 70), (120, 60, 120)))
    counter(im, T, t0, 100000, br, 540, 640, 170, 0.9)
    txt(im, "VOOS CANCELADOS", 540, 800, 76, (255, 110, 110))
    kk = clamp((T - wt(5, "6")) / 0.3)
    if kk > 0: pill(im, "em 6 dias", 540, 960, "w", kk, 56)
    pose(im, "choque", 540, 1320, 300, T)

def aberto_virou(im, T, t0):                 # ABERTO: o mundo se virou (navio, trem) — e o céu voltou
    sky_clouds(im, T, DAY[0], DAY[1], seed=11, speed=30)
    ocean(im, 1150, T)
    ship(im, 760, 1100, 0.8)
    plane(im, 300 + 120 * (T - t0), 420, 360, rot=-8)
    contrail(im, 300 + 120 * (T - t0) - 160, 440, -200, 560, 0.8, 12, T)
    pose(im, "feliz", 300, 1350, 320, T)

def cta_fundo(im, T, t0):                    # fundo do cartão de sugestões
    sky_clouds(im, T, DUSK[0], DUSK[1], seed=3, speed=15)
    bpose(im, "feliz", 860, 1320, 300, T, rot=-8)

def final_alerta(im, T, t0):                 # LOOP: o seu celular apita... (mesma composição da abertura)
    sky_clouds(im, T, DUSK[0], DUSK[1], seed=3, speed=15)
    for j, (x, y, w, rt) in enumerate(((220, 330, 260, -6), (840, 420, 220, 5), (520, 230, 180, -3))):
        contrail(im, x - w * 0.45, y + 10, x - w * 0.45 - 500, y + 60 + 30 * j, 0.8, 10, T)
        plane(im, x, y, w, rot=rt)
    phone(im, 720, 1120, 0.9, T, wt(7, "apita") - 0.1)
    pose(im, "curioso", 300, 1280, 520, T, rot=-6)

SHOTS = [(0.0, abre_alerta), (wt(0, "10"), objeto_10mil), (wt(0, "todos"), aberto_pousar), (wt(0, "Para"), close_sempre),
         (SC[1], pedido_prime),
         (SC[2], lambda im, T, t0: objeto_coisa(im, T, t0, 1, (255, 210, 40))), (wt(2, "você"), aberto_painel), (wt(2, "Atravessar"), aberto_navio),
         (SC[3], lambda im, T, t0: objeto_coisa(im, T, t0, 2, (90, 230, 160))), (wt(3, "um"), objeto_terco), (wt(3, "Remédios"), aberto_remedios),
         (SC[4], bit_trilhas), (wt(4, "Elas"), bit_vapor),
         (SC[5], close_alivio), (wt(5, "em"), aberto_vulcao), (wt(5, "100"), objeto_100mil), (wt(5, "mundo") - 0.25, aberto_virou),
         (SC[6], cta_fundo), (SC[7], final_alerta)]
frame = make_film(SHOTS, None, HOOK=("E SE TODOS OS AVIÕES", "PARASSEM DE VOAR?"), overlay=True, cta_at=SC[6], cta_end=SC[7], art=cena)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (360 * cols, 640 * rows))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), ((j % cols) * 360, (j // cols) * 640))
        sh.save("test.png")
    elif sys.argv[1] == "render": render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio": print(film_soundtrack(frame))
    elif sys.argv[1] == "thumb": print(thumb("E SE TODOS OS AVIÕES PARASSEM DE VOAR?", "capa.png", art=cena))
    elif sys.argv[1] == "shots": print([round(s, 2) for s, _ in SHOTS])
