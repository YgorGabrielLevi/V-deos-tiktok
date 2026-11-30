import sys; sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
from engine import *
from fx import *
from scenery import *
def w(word, occ=0): return tw(find_word(word, occ))
def plano1(im, T, t0):
    im.alpha_composite(nebula()); mascot_pose(im, "curioso", 540, 950, 520, T)
    pedido(im, T, t0, "@fulano_123")
def plano2(im, T, t0):
    im.alpha_composite(nebula(44)); mascot_pose(im, "choque", 380, 820, 460, T, stretch=0.5)
    explica(im, T, t0 + 0.2, "Espaguetificação", "a gravidade puxa seus pés muito mais forte que a cabeça e estica você")
def plano3(im, T, t0):
    im.alpha_composite(nebula(66))
SHOTS = [(HOOK_END, plano1), (w("Seu") - 0.1, plano2), (min(x["t"] for x in WORDS if x["p"] == len(SC) - 1), plano3)]
frame = make_film(SHOTS, None, HOOK=("E SE VOCÊ CAÍSSE", "NUM BURACO NEGRO?"))
ts = [3.5, w("Seu") + 1.6, DUR - 1.0]
sh = Image.new("RGB", (540 * 3, 960))
for j, T in enumerate(ts): sh.paste(frame(T).resize((540, 960)), (j * 540, 0))
sh.save("demo.png"); frame(ts[1]).save("/mnt/user-data/outputs/Bit explicando - prévia.png")
