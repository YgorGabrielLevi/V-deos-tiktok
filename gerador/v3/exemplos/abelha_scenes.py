import sys; sys.path.insert(0, "/home/claude/hoje")
from engine import *

SKY = ((70, 150, 220), (190, 225, 245), "sky"); MEADOW = ((40, 110, 200), (150, 210, 240), "sky")
DUSK = ((60, 40, 80), (20, 15, 35), "dark"); SHOP = ((40, 30, 30), (20, 14, 18), "none"); GREY = ((70, 70, 80), (35, 35, 42), "none")
POLLEN = Particles(45, 4, (255, 220, 80), -14, (0.4, 1.1), (0, 300, W, 1150))

def bee(im, x, y, T, s=1.0, ph=0.0, face=1, alpha=1.0, tilt=None):
    lay = Image.new("RGBA", (int(160 * s), int(130 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = lay.width / 2, lay.height / 2 + 10 * s
    flap = math.sin(T * 40 + ph)
    for sx in (-1, 1):
        wy = cy - 30 * s - 12 * s * flap
        d.ellipse([cx + sx * 6 * s - 26 * s + sx * 10 * s, wy - 26 * s, cx + sx * 6 * s + 26 * s + sx * 10 * s, wy + 18 * s], fill=(230, 245, 255, 190), outline=(255, 255, 255), width=2)
    d.ellipse([cx - 48 * s, cy - 30 * s, cx + 48 * s, cy + 30 * s], fill=(255, 200, 30))
    for k in (-14, 10): d.rectangle([cx + k * s, cy - 29 * s, cx + (k + 12) * s, cy + 29 * s], fill=(30, 25, 20))
    hx = cx + face * 50 * s
    d.ellipse([hx - 18 * s, cy - 18 * s, hx + 18 * s, cy + 18 * s], fill=(30, 25, 20))
    d.ellipse([hx + face * 4 * s - 5 * s, cy - 8 * s, hx + face * 4 * s + 3 * s, cy], fill=(255, 255, 255))
    ang = (12 * math.sin(T * 2.5 + ph)) if tilt is None else tilt
    rot_paste(im, lay, x, y + 6 * math.sin(T * 5 + ph), ang, alpha)

def flower(d, x, y, s=1.0, col=(255, 110, 150), wilt=0.0, T=0.0):
    sway = 6 * math.sin(T * 1.5 + x) * (1 - wilt)
    top_y = y - 170 * s * (1 - 0.35 * wilt)
    tx = x + sway + 40 * wilt * s
    d.line([x, y, tx, top_y], fill=(60, 150 - int(60 * wilt), 60), width=int(10 * s))
    c = tuple(int(v * (1 - 0.55 * wilt) + 120 * 0.55 * wilt) for v in col)
    for k in range(6):
        a = k * math.pi / 3
        px, py = tx + 34 * s * math.cos(a), top_y + 34 * s * math.sin(a) + 30 * wilt * s
        d.ellipse([px - 24 * s, py - 24 * s, px + 24 * s, py + 24 * s], fill=c)
    d.ellipse([tx - 20 * s, top_y - 20 * s, tx + 20 * s, top_y + 20 * s], fill=(255, 200, 40))

def ground(d, y=980, col=(70, 150, 70)):
    d.rectangle([0, y, W, H], fill=col)
    d.rectangle([0, y + 230, W, H], fill=tuple(int(v * 0.45) for v in col))
    for x in range(0, W, 26): d.line([x, y, x + 8, y - 22], fill=(90, 175, 85), width=5)

FL = [(150, 980, (255, 110, 150)), (330, 990, (255, 160, 60)), (540, 975, (180, 120, 255)), (740, 990, (255, 90, 90)), (930, 980, (255, 230, 90))]

def meadow(im, T, wilt=0.0, t0=None):
    d = ImageDraw.Draw(im); ground(d)
    for j, (x, y, c) in enumerate(FL):
        if t0 is None: flower(d, x, y, 1.0, c, wilt, T)
        else: pop(im, T, t0 + j * 0.15, lambda dd, l, x=x, y=y, c=c: flower(dd, x, y, 1.0, c, wilt, T), anchor=(x, y), shadow=False)

def s1(im, T, p):
    meadow(im, T, t0=SC[0] + 0.2); POLLEN.draw(im, T, 0.5)
    tg = wt(0, "desaparecem")
    a = 1 - clamp((T - tg) / 0.8)
    for k in range(6):
        ang = T * 0.9 + k * 1.05
        x = 540 + 380 * math.cos(ang); y = 560 + 170 * math.sin(ang * 1.3)
        if a > 0.02: bee(im, x, y, T, 1.0, k, 1 if math.sin(ang) < 0 else -1, a)
    counter(im, T, wt(0, "vinte"), 20000, br, 540, 360, 120, prefix="+")
    return [("Espécies de abelhas", "w", wt(0, "espécies")), ("Somem de repente", "r", tg)]

def s2(im, T, p):
    meadow(im, T)
    # abelha indo de flor em flor com rastro de pólen
    seg = (T - SC[1]) * 0.55
    i0 = int(seg) % 4; f = seg - int(seg)
    (x0, y0, _), (x1, y1, _) = FL[i0], FL[i0 + 1]
    bx = lerp(x0, x1, ease(f)); by = lerp(y0 - 230, y1 - 230, ease(f)) - 120 * math.sin(f * math.pi)
    for k in range(14):
        ff = max(0, f - k * 0.03)
        px = lerp(x0, x1, ease(ff)); py = lerp(y0 - 230, y1 - 230, ease(ff)) - 120 * math.sin(ff * math.pi)
        paste_c(im, DUST, px - 40, py + 10, 0.8 - k * 0.05, 0.9)
    bee(im, bx, by, T, 1.3, 0, 1, tilt=-15 * math.cos(f * math.pi))
    POLLEN.draw(im, T, 0.7)
    return [("Trabalho invisível", "w", wt(1, "trabalho")), ("Levam o pólen", "g", wt(1, "pólen"))], (1.15 + 0.1 * p, bx, by + 120)

def crop(d, x, y, kind, on):
    c = (255, 255, 255) if on else (120, 120, 130)
    d.rounded_rectangle([x - 100, y - 100, x + 100, y + 100], 30, fill=(255, 255, 255, 40) if on else (0, 0, 0, 60), outline=c, width=6)
    if kind == 0: d.ellipse([x - 45, y - 40, x + 45, y + 50], fill=(220, 40, 40) if on else c); d.line([x, y - 40, x + 10, y - 70], fill=(90, 60, 30), width=8)
    if kind == 1: d.pieslice([x - 70, y - 60, x + 70, y + 80], 180, 360, fill=(40, 160, 60) if on else c); d.pieslice([x - 58, y - 48, x + 58, y + 68], 180, 360, fill=(240, 60, 70) if on else c)
    if kind == 2: d.ellipse([x - 40, y - 55, x + 40, y + 55], fill=(150, 90, 50) if on else c); d.line([x, y - 50, x, y + 50], fill=(90, 50, 20), width=6)
    if kind == 3:
        for k in range(-2, 3): d.ellipse([x + k * 14 - 8, y - 60 + abs(k) * 10, x + k * 14 + 8, y + 60], fill=(230, 200, 60) if on else c)

def s3(im, T, p):
    d = ImageDraw.Draw(im)
    k = clamp((T - wt(2, "três")) / 1.0)
    pos = [(330, 560), (750, 560), (330, 880), (750, 880)]
    for i, (x, y) in enumerate(pos):
        on = not (i == 3 and k > 0.5)
        pop(im, T, SC[2] + 0.3 + i * 0.25, lambda dd, l, x=x, y=y, i=i, on=on: crop(dd, x, y, i, True if i < 3 else on))
        if i < 3 and k > 0: paste_c(im, SPARK, x + 80, y - 80, k, 1.2)
    counter(im, T, wt(2, "três") - 0.1, 3, lambda v: f"{v:.0f}", 400, 300, 120, suffix=" em 4")
    return [("Plantas param de dar frutos", "r", SC[2] + 0.6), ("3 em cada 4 plantações", "r", wt(2, "três") + 0.4)]

def s4(im, T, p):
    d = ImageDraw.Draw(im)
    for yy in (640, 960): d.rectangle([60, yy, 1020, yy + 26], fill=(150, 110, 70))
    items = [(220, 560, 0), (540, 560, 1), (860, 560, 2), (380, 880, 3), (700, 880, 0)]
    names = ["Maçã", "Melancia", "Café", "Amêndoa", "Melão"]
    for j, (x, y, kind) in enumerate(items):
        pop(im, T, SC[3] + 0.2 + j * 0.18, lambda dd, l, x=x, y=y, kind=kind: crop(dd, x, y - 10, kind, True), mode="drop")
        d = ImageDraw.Draw(im)
        tj = SC[3] + 1.2 + j * 0.9
        price = 5 + 3 * j
        mult = 1 + 2.5 * ease((T - tj) / 1.2)
        s = f"R$ {price * mult:.0f}"
        col = (255, 80, 70) if T > tj else (255, 255, 255)
        d.rounded_rectangle([x - 80, y + 95, x + 80, y + 140], 12, fill=(250, 250, 250))
        d.text((x, y + 118), s, font=font(36), fill=col if T > tj else (30, 30, 30), anchor="mm")
        if T > tj:
            d.polygon([(x + 95, y + 135), (x + 115, y + 100), (x + 135, y + 135)], fill=(255, 80, 70))
    return [("Raros no mercado", "r", wt(3, "raros")), ("Preços nas alturas", "r", wt(3, "caros"))]

def jar_draw(d, level):
    x, y = 540, 650
    d.rounded_rectangle([x - 150, y - 200, x + 150, y + 210], 50, fill=(255, 255, 255, 60), outline=(255, 255, 255), width=8)
    h = 380 * level
    if h > 4: d.rounded_rectangle([x - 136, y + 196 - h, x + 136, y + 196], 40, fill=(245, 170, 30))
    d.rounded_rectangle([x - 170, y - 250, x + 170, y - 196], 16, fill=(170, 110, 60))
    d.text((x, y + 20), "MEL", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(120, 70, 20))

def s5(im, T, p):
    meadow(im, T, wilt=ease((T - wt(4, "flores")) / 2.0))
    pop(im, T, SC[4] + 0.1, lambda dd, l: jar_draw(dd, 1 - ease((T - wt(4, "sumiria") + 0.3) / 1.8)), mode="drop")
    return [("Fim do mel", "r", wt(4, "sumiria")), ("Flores somem", "r", wt(4, "flores"))]

def s6(im, T, p):
    d = ImageDraw.Draw(im)
    nodes = [(220, 820, "🌼", (255, 200, 40)), (540, 600, "", (120, 200, 255)), (860, 820, "", (240, 120, 60))]
    labels = ["Plantas", "Animais", "Predadores"]
    tb = wt(5, "reação")
    for j in range(2):
        (x0, y0, _, _), (x1, y1, _, _) = nodes[j], nodes[j + 1]
        br_k = clamp((T - tb - j * 0.4) / 0.4)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        off = 30 * br_k
        d.line([x0, y0, mx - off, my + off * 0.3], fill=(255, 255, 255), width=12)
        d.line([mx + off, my - off * 0.3, x1, y1], fill=(255, 255, 255), width=12)
        if br_k > 0: paste_c(im, SPARK, mx, my, 1 - br_k * 0.5, 2.0)
    for j, (x, y, _, c) in enumerate(nodes):
        def node(dd, l, x=x, y=y, c=c, j=j):
            dd.ellipse([x - 110, y - 110, x + 110, y + 110], fill=c, outline=(255, 255, 255), width=8)
            dd.text((x, y), labels[j], font=font(34), fill=(20, 20, 20), anchor="mm")
        pop(im, T, SC[5] + 0.3 + j * 0.6, node)
    return [("Reação em cadeia", "r", tb)]

def wheat(d, x, y, T, col=(230, 190, 70)):
    sw = 30 * math.sin(T * 2.2 + x * 0.01)
    d.line([x, y, x + sw, y - 300], fill=(150, 170, 60), width=8)
    for k in range(7):
        yy = y - 220 - k * 14
        d.ellipse([x + sw * (1 - k * 0.02) - 14 - 8, yy - 12, x + sw - 2, yy + 12], fill=col)
        d.ellipse([x + sw + 2, yy - 12, x + sw + 22, yy + 12], fill=col)

def s7(im, T, p):
    d = ImageDraw.Draw(im); ground(d, 1000, (110, 150, 60))
    for x in range(60, W, 70): wheat(d, x, 1000 + (x % 3) * 8, T)
    for k in range(6):
        y = 380 + k * 80; x0 = ((T * 420 + k * 230) % (W + 400)) - 300
        d.arc([x0, y, x0 + 300, y + 60], 200, 340, fill=(255, 255, 255), width=6)
    return [("A humanidade não acaba", "g", SC[6] + 0.4), ("Arroz, trigo e milho: vento", "g", wt(6, "vento"))]

def s8(im, T, p):
    d = ImageDraw.Draw(im)
    g = ease((T - wt(7, "pobre")) / 2.0)
    cx, cy = 540, 700
    plate = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(plate)
    d.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], fill=(245, 245, 245), outline=(200, 200, 200), width=10)
    cols = [(230, 50, 60), (255, 160, 30), (120, 200, 60), (160, 80, 200), (255, 220, 60), (240, 90, 120)]
    for k, c in enumerate(cols):
        a = k * math.pi / 3 + 0.3
        gc = tuple(int(v * (1 - g) + 150 * g) for v in c)
        x, y = cx + 170 * math.cos(a), cy + 170 * math.sin(a)
        d.ellipse([x - 85, y - 85, x + 85, y + 85], fill=gc)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=tuple(int(v * (1 - g) + 150 * g) for v in (240, 200, 120)))
    pop(im, T, SC[7] + 0.1, lambda dd, l: l.alpha_composite(plate), anchor=(cx, cy))
    return [("Menos vitaminas", "r", wt(7, "vitaminas")), ("Menos cor e sabor", "r", wt(7, "sabor"))]

def s9(im, T, p):
    d = ImageDraw.Draw(im); ground(d)
    tg = wt(8, "plantar")
    for j, (x, y, c) in enumerate(FL):
        k = ease((T - tg - j * 0.25) / 0.8)
        if k > 0:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            flower(dl, x, y, 0.4 + 0.6 * k, c, 0, T); im.alpha_composite(lay)
    for k in range(3):
        ang = T * 1.1 + k * 2.1
        bee(im, 540 + 330 * math.cos(ang), 520 + 110 * math.sin(ang * 1.4), T, 0.9, k, 1 if math.sin(ang) < 0 else -1)
    POLLEN.draw(im, T, 0.6)
    return [("Não vão sumir de vez", "g", SC[8] + 0.6), ("Plante flores", "g", tg)]

def s10(im, T, p):
    meadow(im, T); POLLEN.draw(im, T, 0.7)
    for k in range(4):
        ang = T * 0.8 + k * 1.6
        bee(im, 540 + 400 * math.cos(ang), 430 + 120 * math.sin(ang * 1.2), T, 1.0, k, 1 if math.sin(ang) < 0 else -1)
    return []

SCENES = [(s1, *SKY), (s2, *MEADOW), (s3, *DUSK), (s4, *SHOP), (s5, *SKY), (s6, *DUSK), (s7, *SKY), (s8, *GREY), (s9, *MEADOW), (s10, *SKY)]
frame = make_frame(SCENES, "E SE AS ABELHAS SUMISSEM?", "ABELHA")
