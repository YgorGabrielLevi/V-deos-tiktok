import sys; sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
from engine import *
from fx import *
from scenery import *
def p(im, T, t0):
    im.alpha_composite(nebula(44)); mascot_pose(im, "feliz", 300, 1150, 380, T)
    bit_pose(im, "feliz", 800, 1150, 400, T); comentario(im, T, t0 + 0.1, "print_teste.png"); pedido(im, T, t0, "@lucas_2009xx", y=300)
frame = make_film([(HOOK_END, p)], None, HOOK=("A", "B"))
frame(HOOK_END + 1.2).save("/mnt/user-data/outputs/Print do comentário - prévia.png")
