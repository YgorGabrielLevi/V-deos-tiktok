import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *          # carrega align.json desta pasta
from fx import *

END = 19.4
def w(i): return WORDS[i]['t']        # tempo da i-ésima palavra do roteiro

# ---------- cenários pré-renderizados ----------
def nebula_bg():
    n = fbm(H // 2, W // 2, 5, 31, base=4); n2 = fbm(H // 2, W // 2, 4, 32, base=7)
    col = colormap(n * 0.8 + n2 * 0.2, [(0, (6, 4, 22)), (0.45, (20, 10, 55)), (0.62, (70, 20, 110)), (0.78, (150, 40, 140)), (1, (255, 120, 170))])
    yy = np.linspace(0, 1, H // 2)[:, None, None]
    col = col * (0.55 + 0.45 * (1 - yy))
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    d = ImageDraw.Draw(im); rnd = random.Random(4)
    for _ in range(420):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1, 1, 2, 2, 3])
        v = rnd.randint(170, 255); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, 255))
    return im
NEB = nebula_bg()

def make_earth(r):
    s = 2 * r; yy, xx = np.mgrid[0:s, 0:s].astype(float)
    nx, ny = (xx - r) / r, (yy - r) / r; d2 = nx ** 2 + ny ** 2; m = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    land = fbm(s, s, 5, 12, base=4); clouds = fbm(s, s, 5, 13, base=6)
    ocean = colormap(land, [(0, (10, 40, 120)), (0.5, (25, 90, 190)), (1, (60, 150, 230))])
    ground = colormap(land, [(0, (40, 110, 50)), (0.6, (70, 150, 60)), (0.8, (150, 140, 80)), (1, (230, 230, 230))])
    col = np.where((land > 0.53)[..., None], ground, ocean)
    cl = np.clip((clouds - 0.55) * 4, 0, 1)[..., None]
    col = col * (1 - cl * 0.85) + 245 * cl * 0.85
    light = np.clip(-0.55 * nx - 0.45 * ny + 0.7 * nz, 0, 1)
    col = col * (0.18 + 0.95 * light[..., None])
    rim = np.clip((np.sqrt(d2) - 0.86) / 0.14, 0, 1)[..., None] * m[..., None]
    col = col * (1 - rim * 0.5) + np.array([120, 180, 255]) * rim * 0.6
    img = np.zeros((s, s, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255)
    img[..., 3] = (np.clip((1 - np.sqrt(d2)) * r / 1.5, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")
EARTH_BIG = make_earth(430)
ATM = glow(430, (90, 160, 255), 0.55)

def dusk_bg():
    im = Image.fromarray(make_bg((40, 10, 70), (255, 120, 90))).convert("RGBA"); d = ImageDraw.Draw(im)
    sx, sy, sr = 540, 900, 260
    sun = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sun)
    for k in range(sr):
        t = k / sr; c = (255, int(220 - 120 * t), int(90 + 60 * t))
        ds.line([sx - math.sqrt(sr * sr - (sr - k) ** 2), sy - sr + k, sx + math.sqrt(sr * sr - (sr - k) ** 2), sy - sr + k], fill=c + (255,))
    for j in range(6): ds.rectangle([0, sy - 60 + j * 34, W, sy - 60 + j * 34 + 8 + j * 2], fill=(0, 0, 0, 0))
    im.alpha_composite(radial(520, (255, 140, 120), 0.55, 1.4), (sx - 520, sy - 520)); im.alpha_composite(sun)
    for k, (col, base, amp, seed) in enumerate([((90, 40, 110), 980, 170, 1), ((60, 25, 85), 1060, 120, 2), ((35, 16, 60), 1130, 70, 3)]):
        rnd = random.Random(seed); pts = [(0, H)]
        for x in range(0, W + 41, 40): pts.append((x, base - amp * abs(math.sin(x / (180 + 60 * k) + seed)) - rnd.uniform(0, 25)))
        pts.append((W, H)); d.polygon(pts, fill=col)
    d.rectangle([0, 1180, W, H], fill=(225, 220, 245))
    for y in range(1180, H, 18): d.line([0, y, W, y], fill=(205, 200, 235), width=2)
    return im
DUSK = dusk_bg()

def rig(d, x, y, s, T):
    c = (30, 20, 40)
    d.polygon([(x - 90 * s, y), (x + 90 * s, y), (x + 25 * s, y - 520 * s), (x - 25 * s, y - 520 * s)], outline=c, width=int(10 * s))
    for k in range(8):
        yy = y - k * 62 * s; hw = 90 * s - k * 8 * s
        d.line([x - hw, yy, x + hw - 8 * s, yy - 62 * s], fill=c, width=int(7 * s)); d.line([x + hw, yy, x - hw + 8 * s, yy - 62 * s], fill=c, width=int(7 * s))
    for k, yy in enumerate([y - 520 * s, y - 300 * s]):
        on = (math.sin(T * 5 + k) > 0)
        d.ellipse([x - 14 * s, yy - 14 * s, x + 14 * s, yy + 14 * s], fill=(255, 70, 70) if on else (90, 30, 30))

def clock_panel(im, T, t0, minutes, x=540, y=880, col=(70, 255, 140)):
    k = clamp((T - t0) / 1.6); v = minutes * ease_out(k)
    mm = int(v); ss = int((v - mm) * 60)
    lay = Image.new("RGBA", (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 30, 880, 400], 40, fill=(18, 18, 26), outline=(70, 70, 90), width=8)
    d.rounded_rectangle([50, 60, 850, 370], 26, fill=(6, 10, 10))
    d.text((450, 215), "88:88", font=font(196), fill=(20, 40, 30), anchor="mm")
    txt = f"{mm:02d}:{ss:02d}"
    g = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((450, 215), txt, font=font(196), fill=col + (255,), anchor="mm")
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); lay.alpha_composite(g)
    refl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(refl).polygon([(60, 60), (420, 60), (260, 370), (60, 370)], fill=(255, 255, 255, 18))
    lay.alpha_composite(refl)
    e = ease_out_back(clamp((T - t0 + 0.25) / 0.45))
    paste_c(im, radial(520, col, 0.25, 1.5), x, y, 1)
    rot = lay.rotate(-4 + 1.5 * math.sin(T * 1.5), resample=Image.BICUBIC, expand=True)
    paste_c(im, rot, x, y + 20 * math.sin(T * 2), clamp((T - t0 + 0.25) * 4), max(0.05, e) * 1.08)

# ---------- planos ----------
# cada plano: (início, fn). Os cortes caem nas palavras da narração.
def A_space(im, T, t0):           # "a Terra inteira" — plano aberto
    im.alpha_composite(NEB)
    z = 1 + 0.05 * (T - t0)
    paste_c(im, ATM, 540, 1000, 1, z); paste_c(im, EARTH_BIG, 540, 1000, 1, z)
    d = ImageDraw.Draw(im)
    k = ease_out(clamp((T - t0) / 0.9)); y0, y1 = 1000 - 430 * z, 1000 - 430 * z + 860 * z * k
    for wdt, a in ((26, 60), (14, 140), (6, 255)): d.line([540, y0, 540, y1], fill=(255, 210, 90, a), width=wdt)
    mascot_pose(im, "curioso", 540, 1000 - 430 * z - 70, 260, T)

def B_dive(im, T, t0):            # "chegaria do outro lado do planeta" — mergulho
    im.alpha_composite(NEB)
    lav = lava_disc(470, T)
    k = clamp((T - t0) / (w(15) + 0.5 - t0))
    cy = 1050 + 0 * k
    paste_c(im, radial(560, (255, 120, 40), 0.5, 1.5), 540, cy, 1)
    paste_c(im, lav, 540, cy)
    d = ImageDraw.Draw(im)
    d.rectangle([540 - 30, cy - 470, 540 + 30, cy + 470], fill=(14, 8, 14))
    d.line([510, cy - 470, 510, cy + 470], fill=(255, 200, 120), width=3); d.line([570, cy - 470, 570, cy + 470], fill=(120, 60, 40), width=3)
    yy = cy - 560 + 1120 * ease(k)
    speed_lines(im, T, 10, 0.8, 490, 590, (255, 220, 160))
    mascot_pose(im, "choque", 540, yy, 330, T, rot=180 * ease(k), stretch=0.3 * math.sin(math.pi * k))
    debris(im, T, 6, 1.0, 8, True, (20, 50), (420, 660))

def C_clock(im, T, t0):           # "em apenas 38 minutos" — objeto grande
    im.alpha_composite(NEB)
    clock_panel(im, T, w(18) - 0.2, 38)
    mascot_pose(im, "feliz", 790, 1290, 360, T, rot=8 * math.sin(T * 3))

def D_ruler(im, T, t0):           # "O furo teria quase 12.750" — Terra enorme cortando a tela
    im.alpha_composite(NEB)
    paste_c(im, ATM, 540, 1650, 1, 2.2); paste_c(im, EARTH_BIG, 540, 1650, 1, 2.2)
    d = ImageDraw.Draw(im); k = ease_out(clamp((T - t0) / 0.8))
    d.line([90, 520, 90 + 900 * k, 520], fill=HL, width=10)
    for x in (90, 90 + 900 * k): d.line([x, 490, x, 550], fill=HL, width=10)
    counter(im, T, w(24) - 0.1, 12750, br, 540, 400, 170, 1.2, suffix=" km")

def E_close(im, T, t0):           # "quilômetros." — close no rosto
    im.alpha_composite(NEB.filter(ImageFilter.GaussianBlur(6)) if False else NEB)
    paste_c(im, EARTH_BIG.filter(ImageFilter.GaussianBlur(8)) if False else EARTH_BIG, 540, 620, 0.55, 1.2)
    mascot_pose(im, "choque", 540, 1420 + 10 * math.sin(T * 2), 1500, T, shake=4)
    drops(im, T, 760, 900, 4)

def F_russia(im, T, t0):          # "O buraco mais fundo ... na Rússia" — paisagem
    im.alpha_composite(DUSK)
    d = ImageDraw.Draw(im); rig(d, 640, 1200, 1.4, T)
    d.ellipse([600, 1185, 680, 1215], fill=(20, 12, 24))
    mascot_pose(im, "curioso", 380, 1150, 420, T)
    k = clamp((T - w(36)) / 0.4)
    if k > 0: pill(im, "Rússia · Poço Kola", 540, 470, "w", k, 50)

def G_compare(im, T, t0):         # "parou em pouco mais de 12" — comparação
    im = im; im.alpha_composite(Image.fromarray(make_bg((60, 34, 24), (20, 10, 8))).convert("RGBA"))
    im.alpha_composite(GROUND)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(30, 20, 50)); d.rectangle([0, 290, W, 310], fill=(225, 220, 245))
    k = ease_out(clamp((T - t0) / 1.0))
    d.rectangle([520, 300, 560, 300 + 60 * k], fill=(10, 6, 8))
    paste_c(im, radial(60, HL, 0.9, 1.5), 540, 300 + 60 * k, 0.9)
    d.text((610, 330), "12 km", font=font(70), fill=HL, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
    k2 = ease_out(clamp((T - t0 - 0.6) / 1.2))
    d.line([300, 320, 300, 320 + 1200 * k2], fill=(255, 255, 255, 180), width=6)
    paste_c(im, radial(60, (255, 255, 255), 0.8, 1.5), 300, 320 + 1200 * k2, 0.8)
    if k2 > 0.9:
        d.text((340, 1000), "6.371 km", font=font(110), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        d.text((345, 1100), "até o centro", font=font(56), fill=(255, 230, 200), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0))
    mascot_pose(im, "curioso", 820, 560, 380, T, rot=6 * math.sin(T * 2))
    return im
def ground_bg():
    n = fbm(H, W // 2, 4, 9, base=6)
    band = np.linspace(0, 1, H)[:, None] + 0.06 * (n - 0.5)
    col = colormap(band, [(0, (110, 80, 50)), (0.22, (150, 100, 60)), (0.23, (95, 60, 40)), (0.45, (120, 70, 45)), (0.46, (170, 70, 35)),
                          (0.7, (200, 80, 30)), (0.71, (230, 120, 40)), (1, (255, 190, 80))])
    col *= (0.82 + 0.3 * n)[..., None]
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((W, H)).convert("RGBA")
    return im
GROUND = ground_bg()

SHOTS = [(HOOK_END, A_space), (w(10), B_dive), (w(16), C_clock), (w(20), D_ruler), (w(25), E_close), (w(26), F_russia), (w(37), G_compare)]
STARTS = [s for s, _ in SHOTS]
HOOKL = ("E SE VOCÊ CAÍSSE", "NUM BURACO NA TERRA?")

def frame(T):
    k = bisect.bisect_right(STARTS, T) - 1
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if k >= 0:
        t0, fn = SHOTS[k]
        out = fn(im, T, t0); im = out if out is not None else im
        z = 1 + 0.06 * clamp((T - t0) / 3) + 0.08 * (1 - ease_out(clamp((T - t0) / 0.22)))   # punch no corte + aproximação lenta
        im = camera(im, z, W / 2, H / 2)
    im.alpha_composite(VIGN)
    if T < HOOK_END: im = hook(im, T, HOOKL)
    progress(im, T, END)
    caption3(im, WORDS, T, hide=T < HOOK_END - 0.3)
    return im.convert("RGB")

if __name__ == "__main__":
    import subprocess
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]
        sh = Image.new("RGB", (360 * len(ts), 640))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), (j * 360, 0))
        sh.save("test.png")
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for f in range(round(a * 30), round(b * 30)): p.stdin.write(frame(f / 30).tobytes())
        p.stdin.close(); p.wait()
