import math, random
from scenes import *
from engine import series_bg, title_block, split_title
from lib import sphere

def badge(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([W/2-300, 1740, W/2+300, 1830], 40, fill=(15, 8, 30, 220), outline=HL, width=5)
    d.text((W/2, 1785), "E SE...? CIÊNCIA", font=font(52), fill=HL, anchor="mm")

def finish(im, title, out):
    title_block(im, split_title(title), y0=180, sz=132); badge(im); im.convert("RGB").save(out)

def capa_apagao(out):        # cidade às escuras, mascote com lanterna
    im = series_bg().copy(); d = ImageDraw.Draw(im); rnd = random.Random(3)
    x = 0
    while x < W:            # prédios apagados (só 1 ou 2 janelas acesas morrendo)
        bw = rnd.uniform(70, 150); bh_ = rnd.uniform(260, 620)
        d.rectangle([x, 1650 - bh_, x + bw, 1650], fill=(16, 10, 30))
        for wy in range(int(1650 - bh_ + 30), 1620, 46):
            for wx in range(int(x + 14), int(x + bw - 20), 34):
                if rnd.random() < 0.06: d.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 200, 90, 120))
        x += bw + rnd.uniform(6, 18)
    d.rectangle([0, 1650, W, H], fill=(10, 6, 20))
    hx, hy = 690, 1290                      # mão direita do mascote segurando a lanterna
    beam = Image.new("RGBA", im.size, (0, 0, 0, 0)); db = ImageDraw.Draw(beam)
    db.polygon([(hx + 40, hy - 20), (1080, 700), (1080, 1120)], fill=(255, 240, 170, 110))
    im.alpha_composite(beam.filter(ImageFilter.GaussianBlur(10)))
    mascot_pose(im, "nervoso", 450, 1200, 620, 0.0, rot=-4, breathe=False, blink=False)
    lant = Image.new("RGBA", (170, 90), (0, 0, 0, 0)); dl = ImageDraw.Draw(lant)
    dl.rounded_rectangle([5, 25, 120, 65], 12, fill=(70, 70, 95), outline=(20, 15, 30), width=6)
    dl.polygon([(115, 15), (165, 0), (165, 90), (115, 75)], fill=(90, 90, 120), outline=(20, 15, 30))
    paste_c(im, lant.rotate(22, expand=True, resample=Image.BICUBIC), hx, hy)
    paste_c(im, radial(80, (255, 250, 210), 1.0, 1.4), hx + 70, hy - 35)
    drops(im, 0.3, 450, 930, 4)
    finish(im, "E SE O MUNDO APAGASSE DE VEZ?", out)

def bee(d, x, y, s, ang=0):
    d.ellipse([x - 50*s, y - 70*s, x + 10*s, y - 10*s], fill=(230, 240, 255, 200), outline=(30, 20, 40), width=int(4*s))
    d.ellipse([x - 10*s, y - 75*s, x + 50*s, y - 15*s], fill=(230, 240, 255, 200), outline=(30, 20, 40), width=int(4*s))
    d.ellipse([x - 60*s, y - 35*s, x + 60*s, y + 35*s], fill=(255, 200, 40), outline=(30, 20, 40), width=int(6*s))
    for k in (-20, 10, 38): d.rectangle([x + k*s - 7*s, y - 33*s, x + k*s + 7*s, y + 33*s], fill=(30, 20, 40))
    d.ellipse([x - 52*s, y - 12*s, x - 38*s, y + 2*s], fill=(30, 20, 40))

def flower(d, x, y, s, wilted=False):
    d.line([x, y, x + (40 if wilted else 0) * s, y + 420*s], fill=(60, 140, 70), width=int(14*s))
    cols = (150, 110, 140) if wilted else (255, 120, 170)
    for k in range(6):
        a = k * math.pi / 3; px, py = x + 55*s*math.cos(a), y + 55*s*math.sin(a) + (25*s if wilted else 0)
        d.ellipse([px - 42*s, py - 42*s, px + 42*s, py + 42*s], fill=cols, outline=(40, 20, 40), width=int(5*s))
    d.ellipse([x - 34*s, y - 34*s, x + 34*s, y + 34*s], fill=(255, 210, 60), outline=(40, 20, 40), width=int(5*s))

def capa_abelhas(out):       # abelhas indo embora, flores murchando, mascote preocupado
    im = series_bg().copy(); d = ImageDraw.Draw(im)
    d.ellipse([-200, 1500, W + 200, 2100], fill=(40, 90, 60))
    flower(d, 220, 1290, 1.0, True); flower(d, 880, 1240, 1.1, True)
    for j, (x, y, s) in enumerate([(820, 620, 0.9), (650, 520, 0.7), (960, 470, 0.55)]):
        bee(d, x, y, s)
        for k in range(5): d.ellipse([x - 90*s - k*38*s, y + 20*s + k*14*s, x - 80*s - k*38*s, y + 30*s + k*14*s], fill=(255, 255, 255, 160))
    mascot_pose(im, "nervoso", 520, 1200, 620, 0.0, rot=8, breathe=False, blink=False)
    d = ImageDraw.Draw(im)
    d.text((920, 900), "?", font=font(140), fill=HL, anchor="mm", stroke_width=10, stroke_fill=(15, 8, 30))
    finish(im, "E SE TODAS AS ABELHAS SUMISSEM?", out)

def capa_tunel(out):         # Terra cortada, mascote caindo pelo túnel de lava
    im = series_bg().copy()
    paste_c(im, atmosphere(), 540, 1230, 1, 1.02); paste_c(im, earth(), 540, 1230, 1, 1.02)
    paste_c(im, radial(330, (255, 120, 40), 0.7, 1.4), 540, 1230)
    paste_c(im, lava_disc(220, 1.0), 540, 1230)
    d = ImageDraw.Draw(im)
    d.rectangle([505, 790, 575, 1670], fill=(14, 8, 14)); d.line([505, 790, 505, 1670], fill=(255, 200, 120), width=4)
    paste_c(im, lava_disc(220, 1.0), 540, 1230, 0.55)
    speed_lines(im, 0.4, 10, 0.6, 360, 720, (255, 230, 170))
    mascot_pose(im, "choque", 540, 860, 520, 0.0, rot=180, stretch=0.25, breathe=False, blink=False)
    drops(im, 0.35, 540, 1080, 4)
    finish(im, "E SE VOCÊ CAÍSSE NUM BURACO NA TERRA?", out)


def hd_moon(r, seed=5):
    """Lua detalhada: mares escuros, crateras com borda clara/sombra, textura fina; feita em 2x e reduzida."""
    R = r * 2; S = 2 * R + 8
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); nx = (xx - S / 2) / R; ny = (yy - S / 2) / R
    rr = nx ** 2 + ny ** 2; nz = np.sqrt(np.clip(1 - rr, 0, 1))
    maria = fbm(S, S, 5, seed, base=3); fine = fbm(S, S, 6, seed + 1, base=24)
    v = 0.78 - 0.32 * np.clip((maria - 0.5) * 3, 0, 1) + 0.12 * (fine - 0.5)
    rng = np.random.default_rng(seed); hx = np.zeros((S, S), np.float32)
    for _ in range(140):
        px, py = rng.uniform(0, S, 2); pr = R * rng.uniform(0.02, 0.14) * (rng.random() ** 1.5 + 0.2)
        d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2) / pr
        bowl = np.clip(1 - d, 0, 1); rim = np.exp(-((d - 1.0) / 0.12) ** 2)
        ang = np.clip(((xx - px) + (yy - py)) / (pr + 1e-3), -1, 1)   # luz vinda de cima à esquerda
        hx += -0.22 * bowl * (0.5 + 0.5 * ang) + 0.16 * rim * (0.5 - 0.5 * ang)
    v = np.clip(v + hx, 0, 1.1)
    light = np.clip(-0.5 * nx - 0.55 * ny + 0.68 * nz, 0, 1)
    lum = 0.12 + 1.0 * light ** 0.8
    col = np.stack([v * 214, v * 214, v * 226], -1) * lum[..., None]
    img = np.zeros((S, S, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255)
    img[..., 3] = (np.clip((1 - np.sqrt(rr)) * R / 2, 0, 1) * 255).astype(np.uint8)
    out = Image.fromarray(img, "RGBA")
    return out.resize((S // 2, S // 2), Image.LANCZOS)

def capa_lua(out):           # a Lua se desfazendo no céu, mascote olhando para cima
    im = series_bg().copy()
    moon = hd_moon(250)
    paste_c(im, radial(380, (220, 220, 255), 0.4, 1.6), 600, 830)
    cut = moon.copy(); a = np.asarray(cut).copy(); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    edge = a.shape[1] * 0.64 + 34 * np.sin(yy / 23.0) + 14 * np.sin(yy / 7.0)
    a[..., 3] = (a[..., 3] * np.clip((edge - xx) / 6, 0, 1)).astype(np.uint8)
    paste_c(im, Image.fromarray(a, "RGBA"), 600, 830)
    rnd = random.Random(7); FRAG = hd_moon(32, seed=9)
    for j in range(45):     # pedaços sumindo para a direita
        x = 760 + rnd.uniform(0, 300) ; y = 830 + rnd.uniform(-220, 220); r = rnd.uniform(6, 26) * (1 - (x - 760) / 360)
        if r > 3: paste_c(im, FRAG.rotate(rnd.uniform(0, 360), resample=Image.BICUBIC), x, y, max(0.15, 1 - (x - 760) / 330), r / 32)
    d = ImageDraw.Draw(im); d.ellipse([-300, 1560, W + 300, 2300], fill=(20, 40, 90))
    for k in range(5): d.arc([-200 + k * 60, 1600 + k * 30, W + 200 - k * 60, 2200], 200, 340, fill=(90, 150, 230), width=5)
    mascot_pose(im, "choque", 380, 1380, 560, 0.0, rot=-10, breathe=False, blink=False)
    finish(im, "E SE A LUA SUMISSE DE REPENTE?", out)

import sys
if "lua" in sys.argv: capa_lua("capa_lua.png"); sys.exit()
capa_apagao("capa_apagao.png"); capa_abelhas("capa_abelhas.png"); capa_tunel("capa_tunel.png"); capa_lua("capa_lua.png")
ims = [Image.open(f"capa_{n}.png") for n in ("apagao", "abelhas", "tunel", "lua")]
sh = Image.new("RGB", (1080*4 + 120, 1920), (255, 255, 255))
for i, a in enumerate(ims): sh.paste(a, (i * 1120, 0))
sh.resize((1600, 690)).save("capas_serie.png")
