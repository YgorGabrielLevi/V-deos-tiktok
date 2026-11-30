import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from engine import *
from fx import *
from scenery import *
def w(word, occ=0): return tw(find_word(word, occ))

_ROCK = {}
def rock(r, seed=4):
    if r not in _ROCK:
        s = 4 * r; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        nx, ny = (xx - s / 2) / (2 * r), (yy - s / 2) / (2 * r)
        n = fbm(s, s, 5, seed, base=5); rr = np.sqrt(nx ** 2 + ny ** 2) * (1 + 0.12 * (n - 0.5))
        nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); light = np.clip(-0.5 * nx - 0.5 * ny + 0.7 * nz, 0, 1)
        col = colormap(n, [(0, (60, 45, 40)), (0.5, (110, 85, 70)), (1, (160, 130, 105))]) * (0.25 + 0.9 * light[..., None])
        hot = np.clip((rr - 0.75) / 0.25, 0, 1)[..., None] * (nx[..., None] > -0.2)
        col = col * (1 - hot) + np.array([255, 150, 50]) * hot
        img = np.zeros((s, s, 4), np.uint8); img[..., :3] = np.clip(col, 0, 255)
        img[..., 3] = (np.clip((1 - rr) * 2 * r / 2, 0, 1) * 255).astype(np.uint8)
        _ROCK[r] = Image.fromarray(img, "RGBA").resize((2 * r, 2 * r), Image.LANCZOS)
    return _ROCK[r]

def meteor(im, x, y, r, T, ang=35, hot=0.0):
    tail = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(tail)
    dx, dy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    for k, (wd, c) in enumerate([(2.2, (255, 90, 30, 90)), (1.5, (255, 160, 60, 140)), (0.8, (255, 240, 200, 200))]):
        L = r * (7 + 0.5 * math.sin(T * 20 + k))
        d.polygon([(x - dy * r * wd * 0.5, y + dx * r * wd * 0.5), (x + dy * r * wd * 0.5, y - dx * r * wd * 0.5), (x + dx * L, y + dy * L)], fill=c)
    im.alpha_composite(tail.filter(ImageFilter.GaussianBlur(r * 0.25)))
    paste_c(im, radial(int(r * 2.4), (255, 170, 80), 0.8, 1.5), x, y)
    paste_c(im, rock(r).rotate(T * 40, resample=Image.BICUBIC), x, y)
    if hot > 0: paste_c(im, radial(int(r * 1.6), (255, 250, 230), 1.0, 1.2), x, y, hot)

def objeto_contagem(im, T, t0):          # OBJETO: contagem regressiva + meteoro pequeno ao longe
    im.alpha_composite(nebula(8))
    meteor(im, 820, 330, 40, T)
    digital_clock(im, T, t0 + 0.2, 10 / 60, 540, 850, countdown=True, dur=w("70") - t0 - 0.5)
    mascot_pose(im, "choque", 250, 1250, 300, T, shake=3)

def aberto_meteoro(im, T, t0):           # ABERTO: o meteoro gigante vindo na direção da Terra
    im.alpha_composite(nebula(12))
    paste_c(im, atmosphere(), 540, 1750, 1, 1.6); paste_c(im, earth(), 540, 1750, 1, 1.6)
    k = ease(clamp((T - t0) / 2.6)); r = int(round((90 + 120 * k) / 10) * 10)
    meteor(im, 760 - 260 * k, 420 + 380 * k, r, T)
    speed_lines(im, T, 14, 0.9, 100, 980, (255, 220, 180))
    counter(im, T, w("70") - 0.1, 70000, br, 540, 300, 150, 1.0, suffix=" km/h")

def pedido_nara(im, T, t0):              # o Bit agradece quem pediu, com o print do comentário
    im.alpha_composite(nebula(44))
    mascot_pose(im, "feliz", 300, 1180, 380, T)
    bit_pose(im, "feliz", 790, 1170, 400, T)
    comentario(im, T, t0 + 0.15, "print_comentario.png", dur=5.0, width=860, y=660)
    pedido(im, T, t0, "@narasantinoo", dur=5.2, y=300)

def aberto_ceu(im, T, t0):               # ABERTO: o céu mais brilhante que o Sol
    k = ease(clamp((T - t0) / 3.5))
    im.alpha_composite(dusk((90 + int(120 * k), 40, 60), (255, 200, 120), snow=False))
    paste_c(im, radial(700, (255, 240, 200), 0.5 + 0.5 * k, 1.3), 700, 520, 1, 1 + k)
    meteor(im, 700, 520, int(round((110 + 60 * k) / 10) * 10), T, ang=60, hot=0.5 + 0.5 * k)
    d = ImageDraw.Draw(im); skyline_y = 1320
    rnd = random.Random(3); x = 0
    while x < W:
        bw = rnd.uniform(60, 140); bh_ = rnd.uniform(120, 360); d.rectangle([x, skyline_y - bh_, x + bw, skyline_y], fill=(25, 15, 30)); x += bw + 8
    d.rectangle([0, skyline_y, W, H], fill=(25, 15, 30))
    mascot_pose(im, "choque", 330, 1180, 360, T, rot=-12)

SHOTS = [(HOOK_END, objeto_contagem), (w("70") - 0.15, aberto_meteoro), (SC[1], pedido_nara), (SC[2], aberto_ceu)]
frame = make_film(SHOTS, None, HOOK=("E SE UM METEORO", "CAÍSSE NA TERRA?"), cta_at=float("inf"))

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; sh = Image.new("RGB", (360 * len(ts), 640))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), (j * 360, 0))
        sh.save("test.png")
    elif sys.argv[1] == "render": render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio": print(film_soundtrack(frame))
