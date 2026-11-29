# MODELO DO ESTILO CINEMATOGRÁFICO (aprovado em 29/11): planos curtos cortando nas palavras,
# mascote como protagonista "você", cenários com luz e objetos grandes.
# Rode numa pasta com align.json (de align_stt.py), narr.mp3 e este arquivo como scenes.py:
#   python3 scenes.py test 3 5 8      -> grade de quadros em test.png
#   python3 scenes.py render 0 45 a.mp4 & python3 scenes.py render 45 <fim> b.mp4   (2 processos)
#   python3 scenes.py audio           -> final_audio.m4a (narração + trilha + efeitos)
import sys, os
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador/v3")
from engine import *
from fx import *
from scenery import *

def w(word, occ=0): return tw(find_word(word, occ))     # início da palavra na narração

# ---------- planos ----------
def aberto_terra(im, T, t0):                 # ABERTO: o planeta e o mascote na beira do buraco
    im.alpha_composite(nebula())
    z = 1 + 0.05 * (T - t0)
    paste_c(im, atmosphere(), 540, 1000, 1, z); paste_c(im, earth(), 540, 1000, 1, z)
    d = ImageDraw.Draw(im); k = ease_out(clamp((T - t0) / 0.9))
    y0 = 1000 - 430 * z; y1 = y0 + 860 * z * k
    for wd, a in ((26, 60), (14, 140), (6, 255)): d.line([540, y0, 540, y1], fill=(255, 210, 90, a), width=wd)
    mascot_pose(im, "curioso", 540, y0 - 70, 260, T)

def aberto_mergulho(im, T, t0):              # ABERTO com ação: o mascote cai pelo túnel de lava
    im.alpha_composite(nebula())
    k = clamp((T - t0) / 1.9); cy = 1050
    paste_c(im, radial(560, (255, 120, 40), 0.5, 1.5), 540, cy, 1)
    paste_c(im, lava_disc(470, T), 540, cy)
    d = ImageDraw.Draw(im)
    d.rectangle([510, cy - 470, 570, cy + 470], fill=(14, 8, 14))
    d.line([510, cy - 470, 510, cy + 470], fill=(255, 200, 120), width=3); d.line([570, cy - 470, 570, cy + 470], fill=(120, 60, 40), width=3)
    speed_lines(im, T, 10, 0.8, 520, 560, (255, 220, 160))
    mascot_pose(im, "choque", 540, cy - 560 + 1120 * ease(k), 330, T, rot=180 * ease(k), stretch=0.3 * math.sin(math.pi * k))
    debris(im, T, 6, 1.0, 8, True, (20, 50), (420, 660))

def objeto_relogio(im, T, t0):               # OBJETO: relógio neon contando até 38:00
    im.alpha_composite(nebula())
    digital_clock(im, T, w("38") - 0.2, 38)
    mascot_pose(im, "rindo", 790, 1290, 360, T, rot=8 * math.sin(T * 3))

def objeto_regua(im, T, t0):                 # OBJETO: Terra enorme saindo por baixo + número contando
    im.alpha_composite(nebula())
    paste_c(im, atmosphere(), 540, 1650, 1, 2.2); paste_c(im, earth(), 540, 1650, 1, 2.2)
    d = ImageDraw.Draw(im); k = ease_out(clamp((T - t0) / 0.8))
    d.line([90, 520, 90 + 900 * k, 520], fill=HL, width=10)
    for x in (90, 90 + 900 * k): d.line([x, 490, x, 550], fill=HL, width=10)
    counter(im, T, w("12.750") - 0.1, 12750, br, 540, 400, 170, 1.2, suffix=" km")

def close_choque(im, T, t0):                 # CLOSE: rosto do mascote enchendo a tela
    im.alpha_composite(nebula())
    paste_c(im, earth(), 540, 620, 0.55, 1.2)
    mascot_pose(im, "choque", 540, 1420 + 10 * math.sin(T * 2), 1500, T, shake=4)
    drops(im, T, 760, 900, 4)

def aberto_russia(im, T, t0):                # ABERTO: paisagem com a sonda do Poço Kola
    im.alpha_composite(dusk())
    d = ImageDraw.Draw(im); tower(d, 640, 1200, 1.4, T)
    d.ellipse([600, 1185, 680, 1215], fill=(20, 12, 24))
    mascot_pose(im, "curioso", 380, 1150, 420, T)
    k = clamp((T - w("Rússia")) / 0.4)
    if k > 0: pill(im, "Rússia · Poço Kola", 540, 470, "w", k, 50)

def objeto_camadas(im, T, t0):               # OBJETO: 12 km x 6.371 km até o centro
    im.alpha_composite(strata())
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(30, 20, 50)); d.rectangle([0, 290, W, 310], fill=(225, 220, 245))
    k = ease_out(clamp((T - t0) / 1.0))
    d.rectangle([520, 300, 560, 300 + 60 * k], fill=(10, 6, 8)); paste_c(im, radial(60, HL, 0.9, 1.5), 540, 300 + 60 * k, 0.9)
    d.text((610, 330), "12 km", font=font(70), fill=HL, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
    k2 = ease_out(clamp((T - t0 - 0.6) / 1.2))
    d.line([300, 320, 300, 320 + 1200 * k2], fill=(255, 255, 255, 180), width=6)
    paste_c(im, radial(60, (255, 255, 255), 0.8, 1.5), 300, 320 + 1200 * k2, 0.8)
    if k2 > 0.9:
        d.text((340, 1000), "6.371 km", font=font(110), fill=(255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        d.text((345, 1100), "até o centro", font=font(56), fill=(255, 230, 200), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0))
    mascot_pose(im, "curioso", 820, 560, 380, T, rot=6 * math.sin(T * 2))

# ... continue com planos para o resto do roteiro, alternando CLOSE / ABERTO / OBJETO ...

SHOTS = [(HOOK_END, aberto_terra), (w("chegaria"), aberto_mergulho), (w("em"), objeto_relogio),
         (w("O"), objeto_regua), (w("quilômetros"), close_choque), (w("O", 1), aberto_russia), (w("parou"), objeto_camadas)]
frame = make_film(SHOTS, "TÚNEL", HOOK=("E SE VOCÊ CAÍSSE", "NUM BURACO NA TERRA?"))

if __name__ == "__main__":
    if sys.argv[1] == "test":
        ts = [float(x) for x in sys.argv[2:]]; sh = Image.new("RGB", (360 * len(ts), 640))
        for j, T in enumerate(ts): sh.paste(frame(T).resize((360, 640)), (j * 360, 0))
        sh.save("test.png")
    elif sys.argv[1] == "render":
        render_film(frame, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "audio":
        print(film_soundtrack(frame))
