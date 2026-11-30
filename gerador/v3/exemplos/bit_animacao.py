import sys, math, random, subprocess
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3"); sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador")
from lib2 import *
from PIL import Image, ImageDraw, ImageFilter
from scenery import nebula, earth, atmosphere, _panel
from sidekick import bit
from mascot import mascot
FPS = 30; DURA = 10.0

def B(expr, size, T, blink_ok=True):
    blink = blink_ok and (T % 2.6) < 0.1
    return bit(expr, max(40, int(round(size / 10) * 10)), blink)

def put(im, spr, x, y, rot=0, sx=1.0, sy=1.0, alpha=1.0):
    if sx != 1 or sy != 1: spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
    if abs(rot) > 0.5: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda v: int(v * 0.3 * alpha)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (int(x - spr.width / 2 + 14), int(y - spr.height / 2 + 22)))
    paste_c(im, spr, x, y, alpha)

def flame(im, x, y, T, k=1.0):
    for j, (r, c) in enumerate([(70, (255, 120, 40)), (45, (255, 200, 80)), (22, (255, 255, 220))]):
        L = (140 + 30 * math.sin(T * 40 + j)) * k
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([(x - r * 0.6 * k, y), (x + r * 0.6 * k, y), (x, y + L)], fill=c + (220,))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

rnd = random.Random(3)
SPARK = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.5, 1.3)) for _ in range(26)]
def burst(im, x, y, k):
    for dx, dy, s in SPARK:
        r = 420 * ease_out(k) * s; a = 1 - k
        if a > 0: sparkle(im, x + dx * r, y + dy * r, k * 10, dx * 7, 1.3 * a + 0.2)

def frame(T):
    im = nebula(23).copy(); d = ImageDraw.Draw(im)
    for j in range(40):   # estrelas passando (sensação de voo no começo)
        sp = 2200 * max(0, 1 - T / 2.0)
        x = (j * 137 - T * sp) % (W + 200) - 100; y = (j * 293) % H
        if sp > 50: d.line([x, y, x + 0.06 * sp, y], fill=(255, 255, 255, 150), width=3)
    BX, BY = 540, 1050
    if T < 2.0:                                   # 1) chega voando de foguinho e pousa
        k = ease_out(clamp(T / 1.5)); x = -250 + (BX + 250) * k; y = 600 + (BY - 600) * ease(clamp(T / 1.6))
        flame(im, x, y + 150, T, 1.8 - 1.3 * clamp((T - 1.2) / 0.4))
        land = clamp((T - 1.6) / 0.4); sq = 0.18 * math.sin(math.pi * land) if land > 0 else 0
        put(im, B("alerta", 480, T), x, y, rot=-25 * (1 - k), sx=1 + sq, sy=1 - sq)
    elif T < 4.0:                                 # 2) olha em volta, pensando
        t = T - 2.0; look = math.sin(t * 3.2) * 18
        put(im, B("pensando", 480, T), BX + look, BY + 6 * math.sin(T * 4), rot=look * 0.4)
        k = ease_out_back(clamp((t - 0.6) / 0.5))
        if k > 0:
            d = ImageDraw.Draw(im)
            d.text((BX + 230, BY - 330 - 10 * math.sin(T * 3)), "?", font=font(int(180 * max(0.1, k))), fill=HL, anchor="mm", stroke_width=10, stroke_fill=(15, 8, 30))
    elif T < 6.6:                                 # 3) abre um holograma e explica
        t = T - 4.0; k = ease_out_back(clamp(t / 0.5))
        holo = Image.new("RGBA", (760, 640), (0, 0, 0, 0)); dh = ImageDraw.Draw(holo)
        dh.rounded_rectangle([10, 10, 750, 630], 40, fill=(30, 220, 230, 45), outline=(120, 255, 240, 220), width=6)
        for yy in range(30, 630, 14): dh.line([20, yy, 740, yy], fill=(120, 255, 240, 18), width=2)
        e = earth(170).rotate(-t * 20, resample=Image.BICUBIC)
        holo.alpha_composite(atmosphere(170).resize((300, 300)), (230, 70)); holo.alpha_composite(e.resize((300, 300)), (230, 70))
        dh.text((380, 470), "OLÁ! EU SOU O", font=font(58), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(10, 30, 40))
        dh.text((380, 560), "BIT", font=font(96), fill=(120, 255, 200), anchor="mm", stroke_width=8, stroke_fill=(10, 30, 40))
        glow = holo.filter(ImageFilter.GaussianBlur(10))
        a = clamp(t * 4) * (0.85 + 0.15 * math.sin(T * 30))
        paste_c(im, glow, 540, 560, a * 0.6, max(0.05, k)); paste_c(im, holo, 540, 560, a, max(0.05, k))
        put(im, B("explicando", 440, T), 740, 1220 + 8 * math.sin(T * 4))
    elif T < 8.4:                                 # 4) o mascote chega e os dois comemoram
        t = T - 6.6; km = ease_out_back(clamp(t / 0.5))
        jump = abs(math.sin(t * 6)) * 90 * clamp((t - 0.4) / 0.3)
        put(im, mascot("feliz", 420), 330, 1120 - jump * 0.8, alpha=clamp(km * 3), sx=max(0.05, km), sy=max(0.05, km))
        put(im, B("feliz", 440, T, False), 760, 1100 - jump)
        for j in range(5): sparkle(im, 200 + j * 170, 520 + 50 * math.sin(j + T * 3), T, j, 1.1)
    else:                                         # 5) pulo com giro + assinatura
        t = T - 8.4; k = clamp(t / 0.9)
        y = BY - 520 * math.sin(math.pi * k); rot = -360 * ease(k)
        if k < 1: burst(im, BX, BY, clamp(t / 1.2))
        put(im, B("feliz" if k < 1 else "explicando", 500, T, False), BX, y, rot=rot)
        kt = ease_out_back(clamp((t - 0.6) / 0.5))
        if kt > 0:
            lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.text((W / 2, 110), "BIT", font=font(170), fill=(120, 255, 200), anchor="mm", stroke_width=14, stroke_fill=(15, 8, 30))
            dl.text((W / 2, 230), "E SE...? CIÊNCIA", font=font(64), fill=HL, anchor="mm", stroke_width=8, stroke_fill=(15, 8, 30))
            paste_c(im, lay, W / 2, 420, clamp(kt * 3), max(0.05, kt))
    z = 1.0 + 0.04 * math.sin(T * 0.6)
    im = camera(im, z, W / 2, H / 2); im.alpha_composite(VIGN)
    return im.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [0.8, 1.8, 3.2, 5.2, 7.4, 8.8, 9.6]
        sh = Image.new("RGB", (270 * len(ts), 480))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((270, 480)), (j * 270, 0))
        sh.save("test.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        a, b = float(sys.argv[3]), float(sys.argv[4])
        for f in range(round(a * FPS), round(b * FPS)): p.stdin.write(frame(f / FPS).tobytes())
        p.stdin.close(); p.wait()
