import sys; sys.path.insert(0, "/home/claude/hoje")
from engine import *

CX, CY, R = 540, 700, 330
SPACE = ((6, 8, 28), (18, 10, 40), "space"); HOT = ((40, 8, 6), (14, 4, 20), "hot"); DEEP = ((10, 6, 18), (4, 4, 10), "dark")

def make_cut(r=R):
    s = 2 * r + 4
    yy, xx = np.mgrid[0:s, 0:s].astype(float)
    nx, ny = (xx - s / 2) / r, (yy - s / 2) / r
    d = np.sqrt(nx ** 2 + ny ** 2)
    col = np.zeros((s, s, 3))
    def band(lo, hi, c0, c1):
        m = (d >= lo) & (d < hi); t = np.clip((d - lo) / (hi - lo), 0, 1)[..., None]
        col[m] = (np.array(c0) * (1 - t) + np.array(c1) * t)[m]
    band(0, 0.19, (255, 252, 215), (255, 215, 90))
    band(0.19, 0.55, (255, 175, 45), (235, 100, 22))
    band(0.55, 0.96, (215, 68, 30), (140, 36, 24))
    band(0.96, 1.0, (125, 95, 62), (85, 66, 48))
    rng = np.random.default_rng(4); tex = np.zeros((s, s))
    for _ in range(26):
        px, py = rng.uniform(0, s, 2); pr = rng.uniform(r * 0.06, r * 0.16)
        tex += 0.10 * np.exp(-(((xx - px) ** 2 + (yy - py) ** 2) / pr ** 2))
    shade = 0.82 + 0.25 * np.clip(-0.55 * nx - 0.6 * ny + 0.6 * np.sqrt(np.clip(1 - d ** 2, 0, 1)), 0, 1)
    col = col * (1 + tex[..., None] * ((d > 0.55) & (d < 0.96))[..., None]) * shade[..., None]
    img = np.zeros((s, s, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255)
    img[..., 3] = (np.clip((1 - d) * r / 1.5, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(img, "RGBA"); dd = ImageDraw.Draw(im)
    dd.rectangle([s / 2 - 17, 0, s / 2 + 17, s], fill=(14, 10, 20, 240))
    dd.line([s / 2 - 17, 0, s / 2 - 17, s], fill=(255, 220, 160, 120), width=3)
    dd.line([s / 2 + 17, 0, s / 2 + 17, s], fill=(255, 220, 160, 120), width=3)
    return im
CUT = make_cut(); CUT_S = make_cut(200)
CGLOW = glow(R, (255, 140, 40), 0.45); CGLOW_S = glow(200, (255, 140, 40), 0.5)
EMB = Particles(50, 3, (255, 160, 60), -30, (0.4, 1.2), (0, 250, W, 1150))
FIG = figure_spr(arms=1.0, s=1.0)

def cut(im, T, t0, cx=CX, cy=CY, small=False, gl=1.0):
    if T < t0: return
    spr, g = (CUT_S, CGLOW_S) if small else (CUT, CGLOW)
    k = ease_out_back(clamp((T - t0) / 0.6))
    paste_c(im, g, cx, cy, 0.6 * gl * clamp((T - t0) / 0.4), max(0.05, k))
    paste_c(im, spr, cx, cy, clamp((T - t0) / 0.25), max(0.05, k) * (1 + 0.01 * math.sin(T * 2)))

def faller(im, x, y, T, spin=0.0, trail=0.0):
    d = ImageDraw.Draw(im)
    for k in range(int(8 * trail)):
        xx = x - 40 + k * 11
        d.line([xx, y - 90 - (60 + k * 17) * trail, xx, y - 60], fill=(255, 255, 255, 110), width=3)
    rot_paste(im, FIG, x, y, spin)

def s1(im, T, p):
    cut(im, T, SC[0] + 0.1)
    def ruler(d, lay):
        y = CY + R + 45
        d.line([CX - R, y, CX + R, y], fill=(255, 255, 255), width=5)
        for x in (CX - R, CX + R): d.line([x, y - 20, x, y + 20], fill=(255, 255, 255), width=5)
    pop(im, T, wt(0, "treze") - 0.3, ruler, mode="left")
    counter(im, T, wt(0, "treze"), 12742, br, CX, CY + R + 120, 100, suffix=" km")
    tj = wt(0, "pulando")
    if T > SC[0] + 0.6:
        hop = 30 * abs(math.sin(T * 4)) if T < tj else 0
        yy = CY - R - 50 - hop + (0 if T < tj else 170 * ease((T - tj) / 1.0))
        faller(im, CX, yy, T, spin=0 if T < tj else (T - tj) * 200)
    return []

def s2(im, T, p):
    EMB.draw(im, T, 0.3)
    cut(im, T, SC[1] - 1)
    y = CY - R + 40 + (R - 80) * ease(p)
    faller(im, CX, y, T, spin=(T - SC[1]) * 260, trail=0.5 + 0.5 * p)
    cam = (1.18 + 0.12 * p, CX, y + 40)
    return [("A queda não para", "w", SC[1] + 0.6), ("Cada vez mais rápido", "r", wt(1, "ganhando"))], cam

def thermo(d, x, y, frac, col):
    d.rounded_rectangle([x - 30, y - 300, x + 30, y + 20], 30, fill=(235, 235, 240))
    d.ellipse([x - 56, y - 10, x + 56, y + 100], fill=col)
    d.rounded_rectangle([x - 16, y - 20 - 270 * frac, x + 16, y + 20], 16, fill=col)
    for k in range(6): d.line([x + 34, y - 30 - k * 45, x + 56, y - 30 - k * 45], fill=(235, 235, 240), width=5)

def s3(im, T, p):
    EMB.draw(im, T, 0.9)
    cut(im, T, SC[2] + 0.05, CX - 150, CY, small=True, gl=1.7)
    k = ease((T - wt(2, "cinco")) / 1.2)
    pop(im, T, SC[2] + 0.5, lambda d, l: thermo(d, 820, 760, 0.2 + 0.75 * k + 0.02 * math.sin(T * 6), (240, 60, 40)), mode="right")
    counter(im, T, wt(2, "cinco"), 5000, br, CX, 975, 120, suffix=" °C")
    for i in range(7): sparkle(im, CX - 150 + 130 * math.cos(i * 0.9 + T * 0.3), CY + 130 * math.sin(i * 0.9 + T * 0.3), T, i, 0.8)
    return [("Calor extremo", "r", SC[2] + 1.0), ("Quente como o Sol", "r", wt(2, "superfície"))]

def s4(im, T, p):
    cut(im, T, SC[3] - 1, CX, CY, small=True, gl=1.2)
    k = 0.5 + 0.5 * math.sin(T * 5)
    for a in range(8):
        def arrow(d, l, a=a):
            ang = a * math.pi / 4
            r0 = 340 - 30 * k; r1 = 235 - 30 * k
            x0, y0 = CX + r0 * math.cos(ang), CY + r0 * math.sin(ang)
            x1, y1 = CX + r1 * math.cos(ang), CY + r1 * math.sin(ang)
            d.line([x0, y0, x1, y1], fill=(255, 255, 255), width=16)
            hx, hy = math.cos(ang), math.sin(ang)
            d.polygon([(x1 - 34 * hx, y1 - 34 * hy), (x1 + 26 * hy, y1 - 26 * hx), (x1 - 26 * hy, y1 + 26 * hx)], fill=(255, 255, 255))
        pop(im, T, SC[3] + 0.3 + a * 0.12, arrow, mode="pop", shadow=False)
    counter(im, T, wt(3, "três"), 3000000, br, CX, 975, 104, suffix="x")
    return [("Pressão esmagadora", "r", wt(3, "três") + 0.4)]

def gauge(d, cx, cy, r, k, T):
    d.ellipse([cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30], fill=(20, 24, 44), outline=(90, 100, 150), width=6)
    d.arc([cx - r, cy - r, cx + r, cy + r], 150, 390, fill=(60, 70, 110), width=40)
    d.arc([cx - r, cy - r, cx + r, cy + r], 150, 150 + 240 * k * 0.95, fill=(255, 210, 40), width=40)
    for i in range(9):
        a = math.radians(150 + 30 * i)
        d.line([cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a), cx + (r - 80) * math.cos(a), cy + (r - 80) * math.sin(a)], fill=(255, 255, 255), width=6)
    a = math.radians(150 + 240 * k * 0.95 + 1.5 * math.sin(T * 20) * k)
    d.line([cx, cy, cx + (r - 60) * math.cos(a), cy + (r - 60) * math.sin(a)], fill=(240, 60, 50), width=14)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(240, 240, 240))

def s5(im, T, p):
    k = ease((T - wt(4, "trinta") + 0.4) / 1.4)
    pop(im, T, SC[4] + 0.1, lambda d, l: gauge(d, CX, 680, 290, k, T), anchor=(CX, 680))
    counter(im, T, wt(4, "trinta") - 0.2, 28000, br, CX, 1010, 100, suffix=" km/h", prefix="~")
    if k > 0.6:
        d = ImageDraw.Draw(im)
        for j in range(10):
            y = 300 + ((j * 97 + T * 900) % 800); x = 80 + (j * 137) % 920
            d.line([x, y, x, y + 70], fill=(255, 255, 255, 90), width=4)
    return [("Se você fosse indestrutível", "w", SC[4] + 0.3), ("Velocidade máxima", "r", wt(4, "trinta"))]

def s6(im, T, p):
    cut(im, T, SC[5] - 1, gl=0.8)
    fy = CY + 14 * math.sin(T * 2)
    for a in range(6):
        def arrow(d, l, a=a):
            ang = a * math.pi / 3 + T * 0.2
            x0, y0 = CX + 175 * math.cos(ang), fy + 175 * math.sin(ang)
            x1, y1 = CX + 100 * math.cos(ang), fy + 100 * math.sin(ang)
            d.line([x0, y0, x1, y1], fill=(120, 235, 140), width=11)
        pop(im, T, wt(5, "gravidade") + a * 0.08, arrow, shadow=False)
    rot_paste(im, FIG, CX, fy + 10, 25 * math.sin(T * 1.3))
    return [("Peso zero no centro", "g", wt(5, "peso")), ("Gravidade igual dos lados", "w", wt(5, "gravidade"))], (1.25, CX, CY + 60)

def clock(d, l, T):
    d.ellipse([700, 290, 880, 470], fill=(240, 240, 245), outline=(255, 210, 40), width=10)
    d.line([790, 380, 790 + 70 * math.sin(T * 6), 380 - 70 * math.cos(T * 6)], fill=(220, 50, 50), width=8)

def s7(im, T, p):
    cut(im, T, SC[6] - 1)
    y = CY + 40 + (R - 60) * ease_out(p * 1.1)
    faller(im, CX, y, T, spin=180 + (T - SC[6]) * 90 * (1 - p))
    pop(im, T, wt(6, "quarenta") - 0.5, lambda d, l: clock(d, l, T))
    counter(im, T, wt(6, "quarenta") - 0.3, 40, lambda v: f"{v:.0f}", 790, 540, 100, suffix=" min")
    return [("Chega do outro lado", "w", wt(6, "outro")), ("~40 minutos de viagem", "w", wt(6, "quarenta"))]

def s8(im, T, p):
    cut(im, T, SC[7] - 1)
    ph = (T - SC[7]) * 1.6
    for k in range(10):
        yk = CY - (R - 70) * math.cos(ph - k * 0.1)
        paste_c(im, DUST, CX, yk, 0.7 - k * 0.06, 1.4)
    y = CY - (R - 70) * math.cos(ph) + 20
    rot_paste(im, FIG, CX, y, 180 if math.sin(ph) < 0 else 0, 1.0)
    return [("Vai e volta", "r", wt(7, "cairia")), ("Para sempre", "r", wt(7, "elevador"))]

def rig(d, l):
    d.polygon([(470, 520), (610, 520), (560, 230), (520, 230)], outline=(230, 230, 230), width=8)
    for yy in range(270, 520, 50): d.line([520 - (yy - 230) * 0.12, yy, 560 + (yy - 230) * 0.12, yy], fill=(230, 230, 230), width=4)
    d.rectangle([500, 200, 580, 232], fill=(240, 120, 40))

def s9(im, T, p):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 520, W, H], fill=(70, 48, 32))
    for k in range(6): d.rectangle([0, 520 + k * 108, W, 526 + k * 108], fill=(92, 66, 44))
    for k in range(18):
        x = (k * 173) % W; y = 600 + (k * 211) % 420; d.ellipse([x - 14, y - 9, x + 14, y + 9], fill=(110, 82, 58))
    d.rectangle([0, 380, W, 520], fill=(40, 60, 90))
    pop(im, T, SC[8] + 0.2, rig, mode="drop")
    k = ease((T - wt(8, "doze") + 0.5) / 1.5)
    d = ImageDraw.Draw(im)
    d.rectangle([530, 520, 550, 520 + 480 * k], fill=(20, 16, 12))
    if k > 0: sparkle(im, 540, 520 + 480 * k, T, 0, 1.0)
    counter(im, T, wt(8, "doze") - 0.2, 12, lambda v: f"{v:.0f}", 820, 760, 140, suffix=" km")
    pop(im, T, wt(8, "doze") + 0.6, lambda d, l: d.text((820, 860), "vs 6.371 km até o centro", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0)), mode="up", shadow=False)
    return [("Impossível de verdade", "g", SC[8] + 0.5), ("Buraco mais fundo: 12 km", "g", wt(8, "doze") + 0.3)]

def s10(im, T, p):
    EMB.draw(im, T, 0.25)
    cut(im, T, SC[9] + 0.05, CX, CY - 40)
    rot_paste(im, FIG, CX, CY - 40 - (R - 90) * math.cos((T - SC[9]) * 1.4), (T - SC[9]) * 120)
    return []

SCENES = [(s1, *SPACE), (s2, *DEEP), (s3, *HOT), (s4, *HOT), (s5, *SPACE), (s6, *SPACE), (s7, *DEEP), (s8, *DEEP), (s9, *SPACE), (s10, *SPACE)]
frame = make_frame(SCENES, "E SE VOCÊ PULASSE NUM BURACO?", "TÚNEL")
