import sys, math, random
import scenes
from scenes import *
from engine import series_bg, title_block, split_title
from mascot import mascot

def badge(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([W/2-300, 1740, W/2+300, 1830], 40, fill=(15, 8, 30, 220), outline=HL, width=5)
    d.text((W/2, 1785), "E SE...? CIÊNCIA", font=font(52), fill=HL, anchor="mm")

def swirl(im, cx, cy, R, n=60, seed=4):
    d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for j in range(n):
        a0 = rnd.uniform(0, 2*math.pi); r0 = rnd.uniform(1.6, 3.2) * R
        pts = []
        for s in range(12):
            r = r0 * (1 - s * 0.035); a = a0 + s * 0.09
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.32))
        c = rnd.choice([(255, 210, 120), (255, 160, 80), (230, 220, 255)])
        d.line(pts, fill=c + (rnd.randint(90, 200),), width=rnd.choice([3, 4, 5]))

def v1(out):   # buraco negro embaixo, mascote sendo puxado e esticando
    im = series_bg().copy()
    cx, cy, R = 540, 1360, 185
    paste_c(im, radial(int(R*3.2), (255, 120, 40), 0.45, 1.6), cx, cy)
    swirl(im, cx, cy, R)
    paste_c(im, blackhole(R, 3.0, tilt=0.3), cx, cy)
    d = ImageDraw.Draw(im); rnd = random.Random(2)
    for j in range(9):                       # riscos de movimento puxando para o buraco
        x = rnd.uniform(330, 690); y0 = rnd.uniform(620, 760); L = rnd.uniform(90, 200)
        d.line([x, y0, x + (cx - x) * 0.15, y0 + L], fill=(255, 255, 255, rnd.randint(120, 210)), width=rnd.choice([5, 6, 8]))
    mascot_pose(im, "choque", 520, 1000, 700, 0.0, rot=-14, stretch=0.32, breathe=False, blink=False)
    drops(im, 0.55, 640, 1020, 4)
    title_block(im, split_title("E SE VOCÊ CAÍSSE NUM BURACO NEGRO?"), y0=180, sz=132)
    badge(im); im.convert("RGB").save(out)

def v2(out):   # buraco negro grande atrás, mascote na frente olhando para trás assustado
    im = series_bg().copy()
    cx, cy, R = 540, 1090, 190
    paste_c(im, radial(int(R*3.4), (255, 120, 40), 0.5, 1.6), cx, cy)
    swirl(im, cx, cy, R, 70, 9)
    paste_c(im, blackhole(R, 5.0, tilt=0.28), cx, cy)
    mascot_pose(im, "choque", 560, 1390, 720, 0.0, rot=8, breathe=False, blink=False)
    drops(im, 0.4, 780, 1150, 4)
    title_block(im, split_title("E SE VOCÊ CAÍSSE NUM BURACO NEGRO?"), y0=180, sz=132)
    badge(im); im.convert("RGB").save(out)

v1("capa_v1.png"); v2("capa_v2.png")
from PIL import Image
a, b = Image.open("capa_v1.png"), Image.open("capa_v2.png")
sh = Image.new("RGB", (1080*2+40, 1920), (255, 255, 255)); sh.paste(a, (0, 0)); sh.paste(b, (1120, 0))
sh.resize((1100, 960)).save("capas_cmp.png")
