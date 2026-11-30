# "E se você caísse num buraco NEGRO?" — estilo cinematográfico (modelo cinematico_tunel.py)
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *

def w(word, occ=0): return tw(find_word(word, occ))

# ---------- cenário novo: buraco negro com disco de acreção ----------
_BHTEX = fbm(256, 1024, 5, 77, base=6)
_BHG = {}
def blackhole(R, T, tilt=0.26, spin=0.07, bright=1.0):
    """sombra preta de raio R, anel de fótons, disco girando (frente passa por cima da sombra)."""
    key = (R, tilt)
    if key not in _BHG:
        Wc, Hc = int(5.6 * R), int(3.4 * R)
        yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float32)
        dx = (xx - Wc / 2) / R; dy0 = (yy - Hc / 2) / R; dy = dy0 / tilt
        rr = np.sqrt(dx ** 2 + dy ** 2); th = np.arctan2(dy, dx)
        rc = np.sqrt(dx ** 2 + dy0 ** 2); thc = np.arctan2(dy0, dx)
        _BHG[key] = (Wc, Hc, rr, th, rc, thc, dy0 > 0)
    Wc, Hc, rr, th, rc, thc, front = _BHG[key]
    def disk(rad, ang, r0, r1):
        ri = np.clip(((rad - r0) / (r1 - r0)) * 255, 0, 255).astype(np.int32)
        ai = (((ang / (2 * np.pi)) + T * spin + rad * 0.05) * 1024).astype(np.int32) % 1024
        tex = _BHTEX[ri, ai]
        k = np.clip((r1 - rad) / (r1 - r0), 0, 1) * (rad > r0)
        fall = np.clip((rad - r0) / 0.12, 0, 1)
        return (0.35 + 0.9 * tex) * k ** 1.3 * fall
    I = disk(rr, th, 1.45, 2.7) * (1 + 0.55 * np.cos(th))           # lado que vem até você mais claro
    I = I * np.clip((1.68 - np.abs(rc * np.sin(thc))) / 0.35, 0, 1) * np.clip((2.78 - np.abs(rc * np.cos(thc))) / 0.3, 0, 1)
    lens = disk(rc * 1.5, thc * 2, 1.45, 2.7) * np.exp(-((rc - 1.32) / 0.22) ** 2) * 0.9
    ring = np.exp(-((rc - 1.07) / 0.045) ** 2) * 1.3
    halo = np.exp(-((rc - 1.0) / 0.5) ** 2) * 0.25 * (rc > 1) * np.clip((1.6 - rc) / 0.4, 0, 1)
    lens = lens * np.clip((1.65 - rc) / 0.2, 0, 1)
    back = np.where(front, 0, I) + lens + ring + halo
    v = np.clip(back * bright, 0, 1.6)
    shadow = rc < 1.0
    v = np.where(shadow, 0, v)
    vf = np.clip(np.where(front, I, 0) * bright, 0, 1.6)
    vt = np.maximum(v, vf)
    col = colormap(np.clip(vt / 1.6, 0, 1), [(0, (60, 10, 0)), (0.25, (200, 60, 10)), (0.5, (255, 150, 40)), (0.75, (255, 220, 150)), (1, (255, 255, 245))])
    a = np.clip(vt * 2.2, 0, 1); a = np.where(shadow & (vf < 0.05), 1.0, a)
    col = np.where((shadow & (vf < 0.05))[..., None], 0, col)
    img = np.dstack([np.clip(col, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)])
    return Image.fromarray(img, "RGBA")

def bh(im, x, y, R, T, **k):
    mark("rumble", T)
    paste_c(im, radial(int(R * 2.6), (255, 120, 40), 0.35, 1.8), x, y)
    paste_c(im, blackhole(R, T, **k), x, y)

def space(seed=31): return nebula(seed)
DEEP = [(0, (2, 2, 10)), (0.5, (8, 8, 30)), (0.7, (30, 15, 60)), (0.85, (70, 30, 90)), (1, (140, 60, 120))]
INSIDE = [(0, (0, 0, 0)), (0.5, (25, 2, 4)), (0.75, (70, 8, 10)), (1, (150, 30, 20))]

def pose(im, expr, x, y, size, T, tint=None, **k):
    """mascote com tinta opcional (ex.: avermelhado pelo desvio para o vermelho)."""
    size = max(20, int(round(size / 10) * 10))
    if tint is None: return mascot_pose(im, expr, x, y, size, T, **k)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); mascot_pose(lay, expr, x, y, size, T, **k)
    a = np.asarray(lay).astype(np.float32); a[..., :3] *= np.array(tint, np.float32)
    im.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"))

def arrow(d, x, y0, y1, wd, col):
    wd = int(wd)
    d.line([x, y0, x, y1 - 40 * (1 if y1 > y0 else -1)], fill=col, width=wd)
    s = 1 if y1 > y0 else -1
    d.polygon([(x - wd * 1.6, y1 - s * wd * 2.6), (x + wd * 1.6, y1 - s * wd * 2.6), (x, y1)], fill=col)

# estrelas para a lente gravitacional
_rnd = random.Random(5)
STARS = [(_rnd.uniform(-200, W + 200), _rnd.uniform(0, H), _rnd.choice([2, 3, 3, 4, 5])) for _ in range(260)]
def lensed_stars(im, T, cx, cy, Re, rs, speed=40):
    d = ImageDraw.Draw(im)
    for x0, y0, s in STARS:
        x = (x0 + T * speed) % (W + 400) - 200; dx, dy = x - cx, y0 - cy; r = math.hypot(dx, dy) + 1e-3
        for sign in (1, -1):
            rp = (r + sign * math.sqrt(r * r + 4 * Re * Re)) / 2
            if abs(rp) < rs: continue
            px, py = cx + dx / r * rp, cy + dy / r * rp
            st = 1 + 3 * Re * Re / (r * r + Re * Re)              # esticada na direção tangencial
            tx, ty = -dy / r, dx / r; L = s * st
            a = 255 if sign > 0 else 150
            d.line([px - tx * L, py - ty * L, px + tx * L, py + ty * L], fill=(230, 230, 255, a), width=max(2, int(s * 0.9)))

def skyline(d, y, col=(14, 10, 26)):
    rnd = random.Random(3); x = 0
    while x < W:
        bw = rnd.uniform(40, 110); bh_ = rnd.uniform(80, 340)
        d.rectangle([x, y - bh_, x + bw, y], fill=col)
        for wy in range(int(y - bh_ + 20), int(y - 10), 34):
            for wx in range(int(x + 10), int(x + bw - 14), 26):
                if rnd.random() < 0.5: d.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 210, 120, 200))
        x += bw + rnd.uniform(4, 16)
    d.rectangle([0, y, W, H], fill=col)

# ---------- planos ----------
def aberto_aproxima(im, T, t0):              # ABERTO: você flutua no espaço, o buraco cresce à frente
    im.alpha_composite(space())
    k = clamp((T - t0) / 1.3)
    bh(im, 540, 760, int(120 + 60 * ease(k)), T)
    pose(im, "curioso", 540 + 30 * math.sin(T * 1.3), 1180, 360, T, rot=6 * math.sin(T * 1.7))

def objeto_sois(im, T, t0):                  # OBJETO: 10 sóis entram e se espremem num ponto
    im.alpha_composite(nebula(5, DEEP))
    k = ease(clamp((T - t0 - 0.7) / 0.45))
    for j in range(10):
        gx, gy = 220 + (j % 5) * 160, 620 + (j // 5) * 220
        x, y = lerp(gx, 540, k), lerp(gy, 730, k)
        def draw(dd, lay, x=x, y=y):
            lay.alpha_composite(radial(95, (255, 190, 60), 0.6, 1.6), (int(x - 95), int(y - 95)))
            dd.ellipse([x - 52, y - 52, x + 52, y + 52], fill=(255, 220, 90), outline=(255, 250, 200), width=5)
        pop(im, T, t0 + j * 0.05, draw, (x, y), shadow=False)
    if k > 0.95:
        d = ImageDraw.Draw(im); d.ellipse([515, 705, 565, 755], fill=(0, 0, 0), outline=(255, 160, 60), width=6)
    counter(im, T, t0 + 0.1, 10, br, 540, 400, 190, 0.6, suffix=" SÓIS")
    pose(im, "choque", 820, 1150, 320, T)

def objeto_raio(im, T, t0):                  # OBJETO: buraco do tamanho de uma cidade, régua de 30 km
    im.alpha_composite(dusk((10, 6, 30), (120, 40, 90), snow=False))
    d = ImageDraw.Draw(im); skyline(d, 1330)
    bh(im, 540, 820, 170, T)
    k = ease_out(clamp((T - w("raio")) / 0.6))
    if k > 0:
        d = ImageDraw.Draw(im)
        d.line([540, 820, 540 + 175 * k, 820], fill=HL, width=10); d.ellipse([530, 810, 550, 830], fill=HL)
        for x in (540, 540 + 175 * k): d.line([x, 790, x, 850], fill=HL, width=8)
    counter(im, T, w("30") - 0.1, 30, br, 540, 470, 180, 0.8, suffix=" km")
    pose(im, "nervoso", 860, 1200, 260, T, rot=-8)

def aberto_mancha(im, T, t0):                # ABERTO: de longe, só uma mancha escura
    im.alpha_composite(space(44))
    z = 1 + 0.05 * (T - t0)
    d = ImageDraw.Draw(im); r = 110 * z
    paste_c(im, radial(int(r * 2.2), (120, 90, 200), 0.35, 1.5), 640, 720)
    d.ellipse([640 - r, 720 - r, 640 + r, 720 + r], fill=(0, 0, 0))
    pose(im, "curioso", 330, 1180, 400, T, rot=-10 + 4 * math.sin(T * 2))
    k = clamp((T - w("mancha")) / 0.4)
    if k > 0: pill(im, "uma mancha escura", 640, 430, "w", k, 50)

def objeto_lente(im, T, t0):                 # OBJETO: as estrelas entortam em volta (lente gravitacional)
    im.alpha_composite(nebula(7, DEEP))
    lensed_stars(im, T, 540, 800, 150 + 40 * clamp((T - t0) / 1.5), 120, 60)
    d = ImageDraw.Draw(im); d.ellipse([420, 680, 660, 920], fill=(0, 0, 0))
    paste_c(im, blackhole(120, T, tilt=0.9, bright=0.6), 540, 800, 0.9)

def close_curioso(im, T, t0):                # CLOSE: você encara as estrelas tortas
    im.alpha_composite(nebula(7, DEEP))
    lensed_stars(im, T, 540, 420, 170, 130, 60)
    d = ImageDraw.Draw(im); d.ellipse([410, 290, 670, 550], fill=(0, 0, 0))
    pose(im, "curioso", 540, 1260 + 8 * math.sin(T * 2), 1450, T)

def objeto_lupa(im, T, t0):                  # OBJETO: lupa gigante mostrando o céu deformado
    im.alpha_composite(space(51))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 255)); lay.alpha_composite(nebula(7, DEEP))
    lensed_stars(lay, T, 540, 760, 200, 130, 80); ImageDraw.Draw(lay).ellipse([420, 640, 660, 880], fill=(0, 0, 0))
    m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
    e = ease_out_back(clamp((T - t0) / 0.5)); R = 330 * max(0.05, e)
    dm.ellipse([540 - R, 760 - R, 540 + R, 760 + R], fill=255)
    im.paste(lay, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.ellipse([540 - R, 760 - R, 540 + R, 760 + R], outline=(200, 200, 220), width=int(30 * e) + 1)
    d.line([540 + R * 0.72, 760 + R * 0.72, 540 + R * 1.35, 760 + R * 1.35], fill=(120, 70, 40), width=int(60 * e) + 1)
    pose(im, "feliz", 260, 1240, 300, T)

def aberto_acelera(im, T, t0):               # ABERTO: você dispara para o buraco sem motor
    im.alpha_composite(space(62))
    bh(im, 540, 1500, 230, T)
    speed_lines(im, T, 22, 1.0, 120, 960, (255, 220, 180), up=False)
    k = ease(clamp((T - t0) / 2.4))
    pose(im, "nervoso", 540, 520 + 380 * k, 340, T, rot=180 * k, stretch=0.18 * k, shake=3)

def objeto_gravidade(im, T, t0):             # OBJETO: medidor de gravidade subindo
    im.alpha_composite(nebula(9, DEEP))
    k = clamp((T - t0) / 2.6)
    v = 1 + 999 * ease(k) ** 3
    gauge(im, T, ease(k), "GRAVIDADE", "", x=900, y0=430, y1=1350, col=(255, 90, 60))
    bh(im, 430, 1260, 120, T)
    ImageDraw.Draw(im).text((470, 330), f"x{br(v)}", font=font(170), fill=(255, 110, 80), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    pose(im, "nervoso", 420, 680 + 120 * k, 380, T, stretch=0.1 * k, shake=2 + 4 * k)

def aberto_pes(im, T, t0):                   # ABERTO: pés para o buraco, cabeça para longe
    im.alpha_composite(space(70))
    bh(im, 540, 1620, 260, T)
    pose(im, "curioso", 540, 820, 420, T, rot=0)
    d = ImageDraw.Draw(im)
    k = ease_out(clamp((T - w("perto")) / 0.5))
    if k > 0:
        arrow(d, 540, 1060, 1060 + 260 * k, 26, (255, 120, 60))
        d.text((640, 1130), "PÉS", font=font(64), fill=(255, 140, 80), anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
    k2 = ease_out(clamp((T - w("cabeça") + 0.6) / 0.5))
    if k2 > 0:
        arrow(d, 540, 590, 590 - 0 + 90 * k2, 12, (150, 200, 255))
        d.text((640, 540), "CABEÇA", font=font(56), fill=(170, 210, 255), anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))

def objeto_setas(im, T, t0):                 # OBJETO: comparação de forças (seta pequena x seta enorme)
    im.alpha_composite(nebula(12, DEEP))
    d = ImageDraw.Draw(im)
    big_panel(im, T, t0, ["PUXÃO"], 540, 380, (255, 120, 60))
    k = ease_out(clamp((T - t0 - 0.2) / 0.6)); k2 = ease_out(clamp((T - w("muito") + 0.4) / 0.8))
    arrow(d, 330, 720, 720 + 180 * k, 22, (150, 200, 255))
    d.text((330, 660), "CABEÇA", font=font(56), fill=(170, 210, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    arrow(d, 750, 720, 720 + 180 * k + 520 * k2, 22 + 30 * k2, (255, 120, 60))
    d.text((750, 660), "PÉS", font=font(64), fill=(255, 140, 80), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))

def close_choque(im, T, t0):                 # CLOSE: susto
    im.alpha_composite(nebula(15, INSIDE))
    bh(im, 540, 430, 150, T)
    pose(im, "choque", 540, 1280, 1500, T, shake=5)
    drops(im, T, 760, 900, 4)

def aberto_estica(im, T, t0):                # ABERTO: o corpo esticando rumo ao buraco
    im.alpha_composite(space(81))
    bh(im, 540, 1560, 280, T, spin=0.12)
    k = ease(clamp((T - w("esticar") + 0.3) / 1.2))
    pose(im, "choque", 540 + 20 * math.sin(T * 2), 820 + 100 * k, 380, T, stretch=0.25 + 1.1 * k, shake=3)
    speed_lines(im, T, 10, 0.7, 380, 700, (255, 200, 160), up=False)

def close_nervoso(im, T, t0):                # CLOSE: rosto já esticado
    im.alpha_composite(nebula(18, DEEP))
    paste_c(im, radial(700, (255, 120, 40), 0.35, 1.6), 540, 1900)
    pose(im, "nervoso", 540, 1250, 1300, T, stretch=0.25, shake=4)

def objeto_espaguete(im, T, t0):             # OBJETO: o nome no painel + você virando espaguete
    im.alpha_composite(nebula(21, DEEP))
    big_panel(im, T, t0, ["ESPAGUETI-", "FICAÇÃO"], 540, 470, HL)
    bh(im, 540, 1700, 200, T)
    k = ease(clamp((T - t0) / 1.2))
    pose(im, "rindo", 540, 1050 + 60 * k, 300, T, stretch=0.6 + 1.6 * k, rot=8 * math.sin(T * 3))

def aberto_observador(im, T, t0):            # ABERTO: a nave de quem ficou lá fora, olhando de longe
    im.alpha_composite(space(90))
    paste_c(im, blackhole(70, T), 830, 520, 0.95)
    d = ImageDraw.Draw(im); x, y = 360 + 15 * math.sin(T), 1050
    d.polygon([(x - 260, y + 60), (x + 200, y + 60), (x + 280, y), (x + 200, y - 60), (x - 260, y - 60)], fill=(170, 175, 200), outline=(230, 230, 245))
    d.rectangle([x - 300, y - 40, x - 260, y + 40], fill=(90, 90, 110))
    paste_c(im, radial(90, (255, 140, 60), 0.9, 1.6), x - 330, y)
    for j in range(4): d.ellipse([x - 180 + j * 90, y - 22, x - 140 + j * 90, y + 18], fill=(120, 220, 255))
    d.line([x + 250, y - 10, 820, 540], fill=(120, 220, 255, 90), width=6)
    k = clamp((T - w("fora") + 0.2) / 0.4)
    if k > 0: pill(im, "lá fora", 360, 880, "w", k, 50)

def aberto_lento(im, T, t0):                 # ABERTO: você na borda, ficando lento e vermelho
    im.alpha_composite(nebula(24, DEEP))
    bh(im, 540, 1450, 330, T, spin=0.02)
    kr = ease(clamp((T - w("vermelho")) / 1.0)); kl = ease(clamp((T - w("lento")) / 1.5))
    tint = (1.0, 1 - 0.65 * kr, 1 - 0.75 * kr)
    tt = t0 + (T - t0) * (1 - 0.8 * kl)                       # o tempo dele desacelera
    pose(im, "nervoso", 540, 820 + 40 * math.sin(tt * 1.5), 400, tt, tint=tint)
    big = font(64); d = ImageDraw.Draw(im)
    if kl > 0.05: d.text((540, 420), "CÂMERA LENTA", font=big, fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))

def objeto_congelado(im, T, t0):             # OBJETO: o relógio dele parado na borda
    im.alpha_composite(nebula(27, INSIDE))
    big_panel(im, T, t0, ["00:00:00"], 540, 620, (255, 70, 60))
    if math.sin(T * 9) > 0: d = ImageDraw.Draw(im); d.text((540, 380), "PARADO", font=font(70), fill=(255, 90, 80), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    pose(im, "choque", 540, 1150, 380, t0, tint=(1.0, 0.35, 0.3), breathe=False, blink=False)

def close_determinado(im, T, t0):            # CLOSE: para você, tudo normal
    im.alpha_composite(nebula(30, DEEP))
    digital_clock(im, T, t0, 2, 540, 400, (70, 255, 140))
    pose(im, "determinado", 540, 1300, 1450, T)

def aberto_horizonte(im, T, t0):             # ABERTO: você cruza a borda escura
    im.alpha_composite(nebula(33, DEEP))
    k = ease(clamp((T - t0) / 2.4))
    bh(im, 540, 1300 + 300 * (1 - k), 520, T, tilt=0.35)
    pose(im, "determinado", 540, 620 + 600 * k, 320 - 120 * k, T, rot=20 * k)

_RAYS = None
def rays():
    global _RAYS
    if _RAYS is None:
        _RAYS = []
        for b in np.linspace(-520, 520, 15):
            p = np.array([-80.0, 840 + b]); v = np.array([9.0, 0.0]); pts = [tuple(p)]; fell = False
            for _ in range(240):
                r = p - np.array([540, 840]); dist = np.linalg.norm(r)
                if dist < 150: fell = True; break
                v = v - r / dist * 2.6e5 / dist ** 2 * 0.09; v = v / np.linalg.norm(v) * 9; p = p + v; pts.append(tuple(p))
                if p[0] > W + 80 or p[1] < -80 or p[1] > H + 80: break
            _RAYS.append((pts, fell))
    return _RAYS

def objeto_luz(im, T, t0):                   # OBJETO: raios de luz curvando e caindo no buraco
    im.alpha_composite(nebula(36, DEEP))
    d = ImageDraw.Draw(im); k = clamp((T - t0) / 1.6)
    for pts, fell in rays():
        n = max(2, int(len(pts) * k)); col = (255, 230, 120) if fell else (180, 200, 255)
        d.line(pts[:n], fill=col + (230,), width=6 if fell else 4)
    d.ellipse([390, 690, 690, 990], fill=(0, 0, 0))
    paste_c(im, blackhole(150, T, tilt=0.9, bright=0.5), 540, 840, 0.8)
    kk = clamp((T - w("luz") + 0.1) / 0.3)
    if kk > 0: pill(im, "nem a luz escapa", 540, 380, "w", kk, 52)

def close_choque2(im, T, t0):                # CLOSE: não existe volta (dentro, tudo vermelho-escuro)
    im.alpha_composite(nebula(39, INSIDE))
    pose(im, "choque", 540, 1280, 1500, T, shake=6, tint=(1.0, 0.8, 0.75))

def aberto_centro(im, T, t0):                # ABERTO: todos os caminhos levam ao centro
    im.alpha_composite(nebula(42, INSIDE))
    d = ImageDraw.Draw(im); cx, cy = 540, 820
    for j in range(16):
        a0 = j * math.pi / 8 + T * 0.6; pts = []
        for s in range(40):
            r = 900 * (1 - s / 40); a = a0 + (1 - r / 900) * 2.2; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.line(pts, fill=(255, 120, 80, 140), width=5)
    for j in range(6):
        r = (900 * (1 - ((T * 0.4 + j / 6) % 1)))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 90, 60, 90), width=4)
    paste_c(im, radial(80, (255, 240, 220), 1.0, 1.4), cx, cy)
    k = ease(clamp((T - t0) / 3.6)); a = T * 2.0; r = 480 * (1 - k)
    pose(im, "nervoso", cx + r * math.cos(a), cy + r * math.sin(a), 300 * (1 - 0.7 * k) + 20, T, rot=-math.degrees(a))
    kk = clamp((T - w("centro")) / 0.3)
    if kk > 0: pill(im, "centro", cx, 330, "w", kk, 52)

def close_feliz(im, T, t0):                  # CLOSE: alívio, a boa notícia
    im.alpha_composite(dusk((60, 20, 110), (255, 170, 110), snow=False))
    pose(im, "feliz", 540, 1280, 1500, T)
    for j in range(5): sparkle(im, 200 + j * 170, 420 + 60 * math.sin(j + T * 2), T, j)

def aberto_terra(im, T, t0):                 # ABERTO: você em casa, o buraco bem longe
    im.alpha_composite(nebula())
    paste_c(im, atmosphere(), 300, 1150, 1, 0.9); paste_c(im, earth(), 300, 1150, 1, 0.9)
    pose(im, "feliz", 300, 700, 260, T)
    paste_c(im, blackhole(36, T), 880, 420, 0.95)
    k = clamp((T - t0 - 0.3) / 0.4)
    if k > 0: pill(im, "Gaia BH1", 820, 560, "w", k, 44)
    d = ImageDraw.Draw(im); kk = ease_out(clamp((T - t0) / 1.6))
    for j in range(int(18 * kk)):
        x0 = 420 + j * 25; y0 = 1010 - j * 33
        d.ellipse([x0 - 5, y0 - 5, x0 + 5, y0 + 5], fill=(255, 255, 255, 180))

def objeto_distancia(im, T, t0):             # OBJETO: 1.600 anos-luz contando
    im.alpha_composite(space(57))
    big_panel(im, T, t0, ["ATÉ O MAIS PRÓXIMO", "ANOS-LUZ"], 540, 880, (120, 200, 255))
    counter(im, T, t0, 1600, br, 540, 540, 220, 1.0)
    pose(im, "rindo", 780, 1260, 320, T, rot=8 * math.sin(T * 3))

def aberto_gigante(im, T, t0):               # ABERTO: buraco gigante, você cruza a borda tranquilo
    im.alpha_composite(nebula(60, DEEP))
    bh(im, 540, 1080, 420, T, spin=0.03, tilt=0.22)
    k = ease(clamp((T - w("cruzaria")) / 1.6))
    pose(im, "feliz", 540, 470 + 400 * k, 230, T, rot=10 * math.sin(T * 1.5))
    kk = clamp((T - t0 - 0.2) / 0.4)
    if kk > 0: pill(im, "buraco negro gigante", 540, 300, "w", kk, 48)

def close_rindo(im, T, t0):                  # CLOSE: sem sentir nada
    im.alpha_composite(nebula(63))
    pose(im, "rindo", 540, 1280, 1500, T)

def final(im, T, t0):                        # fundo do CTA
    im.alpha_composite(nebula(66, DEEP))
    paste_c(im, blackhole(150, T), 540, 1640, 0.8)

SHOTS = [(HOOK_END, aberto_aproxima), (w("10"), objeto_sois), (w("espremida"), objeto_raio),
         (w("De", 2), aberto_mancha), (w("Mas"), objeto_lente), (w("entortadas"), close_curioso), (w("como"), objeto_lupa),
         (w("Você", 1), aberto_acelera), (w("gravidade"), objeto_gravidade),
         (w("Seus"), aberto_pes), (w("cabeça"), objeto_setas), (w("muito"), close_choque),
         (w("Seu"), aberto_estica), (w("Os"), close_nervoso), (w("espaguetificação"), objeto_espaguete),
         (w("Quem"), aberto_observador), (w("você", 2), aberto_lento), (w("até"), objeto_congelado),
         (w("Para", 1), close_determinado), (w("Você", 4), aberto_horizonte), (w("Dali"), objeto_luz),
         (w("Não"), close_choque2), (w("Todo"), aberto_centro),
         (w("boa"), close_feliz), (w("buraco", 2), aberto_terra), (w("1.600"), objeto_distancia),
         (w("E", 1), aberto_gigante), (w("sem", 1), close_rindo), (w("Quer"), final)]
frame = make_film(SHOTS, "BURACO", HOOK=("E SE VOCÊ CAÍSSE", "NUM BURACO NEGRO?"))

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (360 * cols, 640 * rows))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), ((j % cols) * 360, (j // cols) * 640))
        sh.save("test.png")
    elif sys.argv[1] == "render":
        render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio":
        print(film_soundtrack(frame))
    elif sys.argv[1] == "thumb":
        print(thumb("E SE VOCÊ CAÍSSE NUM BURACO NEGRO?", "capa.png"))
