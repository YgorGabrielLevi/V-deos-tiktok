import sys, os, json, math, bisect, random
sys.path.insert(0, "/home/claude/v-deos-tiktok/gerador")
from lib2 import *
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mascot import mascot
import fx as _fx

A = json.load(open("align.json"))
WORDS = A["words"]; SC = A["scenes"]; DUR = A["dur"]; BIT_P = A.get("bit_paras", [])   # parágrafos falados pelo Bit
for _k, _w in enumerate(WORDS):  # fim da palavra (align_stt.py traz o exato; senão estima)
    if "e" not in _w: _w["e"] = WORDS[_k + 1]["t"] - 0.05 if _k + 1 < len(WORDS) else DUR
WL = [(w["w"], w["h"]) for w in WORDS]
WT = [w["t"] for w in WORDS]

def wt(pi, word, occ=0):
    k = 0
    for w in WORDS:
        if w["p"] == pi and w["w"].lower().strip('.,"?!:').startswith(word.lower()):
            if k == occ: return w["t"]
            k += 1
    raise KeyError((pi, word))

def scene_end(i):
    return SC[i + 1] if i + 1 < len(SC) else DUR + 0.6

BGS = {}
def bg(top, bot):
    k = (top, bot)
    if k not in BGS: BGS[k] = Image.fromarray(make_bg(top, bot)).convert("RGBA")
    return BGS[k]

# ---------- registro de eventos sonoros (preenchido numa passada seca) ----------
SFX = []
_counter = counter
def counter(im, T, t0, *a, **k):
    SFX.append(("pling", t0)); return _counter(im, T, t0, *a, **k)

# ---------- entrada animada de um grupo de elementos ----------
def pop(im, T, t0, draw, anchor=None, mode="pop", dur=0.55, shadow=True):
    """draw(d, lay) desenha o grupo numa camada; ele entra com quique (pop), deslizando (up/left/right) ou caindo (drop)."""
    SFX.append(("tick", t0))
    k = (T - t0) / dur
    if k <= 0: return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(lay), lay)
    bb = lay.getbbox()
    if not bb: return
    crop = lay.crop(bb)
    cx0, cy0 = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    ax, ay = anchor if anchor else (cx0, cy0)
    sc, dx, dy, al = 1.0, 0, 0, 1.0
    if k < 1:
        e = ease_out_back(k); al = clamp(k * 2.5)
        if mode == "pop": sc = max(0.05, e)
        elif mode == "up": dy = 260 * (1 - e)
        elif mode == "drop": dy = -420 * (1 - e)
        elif mode == "left": dx = -700 * (1 - ease_out(k))
        elif mode == "right": dx = 700 * (1 - ease_out(k))
    if sc != 1.0:
        crop = crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.BILINEAR)
    px = ax + (cx0 - ax) * sc - crop.width / 2 + dx
    py = ay + (cy0 - ay) * sc - crop.height / 2 + dy
    if shadow:
        sh = Image.new("RGBA", crop.size, (0, 0, 0, 0))
        sh.putalpha(crop.getchannel("A").point(lambda v: int(v * 0.45 * al)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(sh, (int(px + 14), int(py + 22)))
    if al < 0.999:
        crop.putalpha(crop.getchannel("A").point(lambda v: int(v * al)))
    im.alpha_composite(crop, (int(px), int(py)))

def rot_paste(im, spr, x, y, ang, alpha=1.0):
    r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    paste_c(im, r, x, y, alpha)

# ---------- fundos com profundidade (parallax) ----------
def _cloud(seed, w=420):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (w + 80, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(7):
        x = rnd.uniform(40, w - 40); y = rnd.uniform(70, 150); r = rnd.uniform(45, 85)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 255, 255, 235))
    return lay.filter(ImageFilter.GaussianBlur(3))
CLOUDS = [_cloud(s) for s in range(4)]
STAR_FAR = Particles(90, 21, (200, 210, 255), -2, (0.25, 0.6), (0, 0, W, H))
STAR_NEAR = Particles(35, 22, (255, 255, 255), -9, (0.5, 1.2), (0, 0, W, H))
EMBER_FAR = Particles(40, 23, (255, 140, 50), -25, (0.3, 0.8), (0, 0, W, H))

def parallax(im, kind, T):
    if kind == "space":
        STAR_FAR.draw(im, T, 0.7); STAR_NEAR.draw(im, T, 0.9)
    elif kind == "hot":
        EMBER_FAR.draw(im, T, 0.7)
    elif kind == "sky":
        for j, (speed, y, a, s) in enumerate([(14, 300, 0.55, 0.7), (32, 470, 0.85, 1.0), (22, 620, 0.7, 0.85)]):
            x = (T * speed + j * 420) % (W + 600) - 300
            paste_c(im, CLOUDS[j], x, y, a, s)
    elif kind == "dark":
        STAR_FAR.draw(im, T, 0.35)

def figure(d, x, y, s=1.0, col=(255, 255, 255), arms=0.0):
    d.ellipse([x - 16 * s, y - 60 * s, x + 16 * s, y - 28 * s], fill=col)
    d.line([x, y - 28 * s, x, y + 10 * s], fill=col, width=int(9 * s))
    a = arms
    d.line([x, y - 18 * s, x - 26 * s, y - 18 * s - 22 * s * a], fill=col, width=int(7 * s))
    d.line([x, y - 18 * s, x + 26 * s, y - 18 * s - 22 * s * a], fill=col, width=int(7 * s))
    d.line([x, y + 10 * s, x - 16 * s, y + 42 * s], fill=col, width=int(8 * s))
    d.line([x, y + 10 * s, x + 16 * s, y + 42 * s], fill=col, width=int(8 * s))

def figure_spr(col=(255, 255, 255), arms=1.0, s=1.0):
    lay = Image.new("RGBA", (int(140 * s), int(160 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    figure(d, lay.width / 2, lay.height / 2 + 6 * s, s, col, arms); return lay


# ---------- abertura (quadro 0 = capa no feed) e capa em série ----------
# O quadro 0 mostra o mascote em choque enchendo a tela e o título grande em cima;
# em ~2,3 s ele "explode" para a primeira cena. A capa (thumb) usa o mesmo visual.
SERIES_TOP, SERIES_BOT = (70, 24, 140), (24, 8, 52)
HOOK_END = 2.3
OVERLAY_END = 2.0   # com make_film(overlay=True): por quanto tempo o título fica por cima da ação
_SERIES_BG = None
def series_bg():
    global _SERIES_BG
    if _SERIES_BG is None:
        im = Image.fromarray(make_bg(SERIES_TOP, SERIES_BOT)).convert("RGBA")
        g = radial(620, (255, 210, 40), 0.22, 1.6); paste_c(im, g, W / 2, 1050)
        rnd = random.Random(11); d = ImageDraw.Draw(im)
        for _ in range(120):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([2, 2, 3, 4])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 220, 255, 200))
        _SERIES_BG = im
    return _SERIES_BG

def split_title(title):
    """'E SE VOCÊ CAÍSSE NUM BURACO?' -> ('E SE VOCÊ CAÍSSE', 'NUM BURACO?') (equilibrado)."""
    w = title.split(); best = (1e9, 1)
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:]); best = min(best, (abs(len(a) - len(b)), k))
    k = best[1]; return " ".join(w[:k]), " ".join(w[k:])

def _fit_font(text, maxw, sz):
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while sz > 50 and d.textlength(text, font=font(sz)) > maxw: sz -= 4
    return font(sz)

def title_block(im, lines, y0=330, sz=118, alpha=1.0, scale=1.0):
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = min((_fit_font(ln, W - 110, sz) for ln in lines), key=lambda ff: ff.size)
    sz = f.size
    for k, ln in enumerate(lines):
        d.text((W / 2, 90 + k * (sz + 28)), ln, font=f, fill=(255, 255, 255) if k == 0 else HL, anchor="mm",
               stroke_width=12, stroke_fill=(15, 8, 30))
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), lay)
    paste_c(im, out, W / 2, y0 + 120, alpha, scale)

_HOOK_ART = {}
def hook(im, T, lines, art=None):
    """abertura (quadro 0 = o que aparece no feed). Com art (a mesma cena da capa, desde 01/12),
    a abertura mostra a cena do vídeo em vez do mascote genérico."""
    if T >= HOOK_END: return im
    k = clamp((T - (HOOK_END - 0.45)) / 0.45)          # 0 parado, 1 saiu
    a = 1 - ease(k)
    if art is not None:
        key = id(art)
        if key not in _HOOK_ART:
            lay = series_bg().copy(); art(lay); _HOOK_ART[key] = lay
        lay = _HOOK_ART[key]
        z = (1 + 0.03 * T) * (1 + 0.4 * ease(k))
        ov = camera(lay.copy(), z, W / 2, H / 2)
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(ov)
        title_block(im, lines, y0=180, sz=132, alpha=a, scale=1 + 0.15 * ease(k))
        return im
    ov = series_bg().copy(); ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(ov)
    shake = 9 * math.sin(T * 45) * clamp(1 - T / 0.7)
    sc = (1 + 0.025 * math.sin(T * 7)) * (1 + 0.5 * ease(k))
    paste_c(im, mascot("choque", 1200), W / 2 + shake, 1060, a, sc)
    title_block(im, lines, alpha=a, scale=1 + 0.15 * ease(k))
    return im

def cta_mascot(im, T, t0):
    if T < t0: return
    k = clamp((T - t0) / 0.5)
    sc = max(0.05, ease_out_back(k)) * (1 + 0.03 * math.sin(T * 6))
    paste_c(im, mascot("feliz", 460), W / 2, 790 - 18 * abs(math.sin(T * 4)), clamp(k * 3), sc)

def thumb(title, out="capa.png", expr="choque", art=None):
    """Capa em série para o YouTube (campo Miniatura) e o TikTok: fundo roxo, 2 linhas, mascote.
    art(im): desenha a CENA DO VÍDEO na capa (desde 30/11, obrigatório): o mascote interagindo com o
    elemento do tema, como uma prévia do que acontece no vídeo (ex.: sendo sugado pelo buraco negro).
    Mantém fundo roxo, título branco/amarelo e selo — só a cena muda de vídeo para vídeo."""
    im = series_bg().copy()
    if art is not None:
        art(im)
        title_block(im, split_title(title), y0=180, sz=132)
    else:
        title_block(im, split_title(title), y0=250, sz=132)
        paste_c(im, mascot(expr, 1280), W / 2, 1180)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([W / 2 - 300, 1740, W / 2 + 300, 1830], 40, fill=(15, 8, 30, 220), outline=HL, width=5)
    d.text((W / 2, 1785), "E SE...? CIÊNCIA", font=font(52), fill=HL, anchor="mm")
    im.convert("RGB").save(out)
    return out

def make_frame(SCENES, TITLE, CTA_WORD, HOOK=None):
    HOOK = HOOK or split_title(TITLE)
    cta_t = wt(len(SC) - 1, "quer")
    def frame(i, T):
        fn, top, bot, par = SCENES[i]
        t0, t1 = SC[i], scene_end(i)
        p = clamp((T - t0) / max(0.1, t1 - t0))
        im = bg(top, bot).copy()
        parallax(im, par, T)
        out = fn(im, T, p)
        cam = None
        if isinstance(out, tuple): labels, cam = out
        else: labels = out or []
        if cam is None:
            z = 1.0 + 0.07 * ease(p)
            cam = (z, W / 2 + 25 * math.sin(i * 1.7) * p, H / 2 - 60 + 30 * math.cos(i * 1.3) * p)
        z, ccx, ccy = cam
        hw, hh = W / (2 * z), H / (2 * z)
        ccx = min(max(ccx, hw), W - hw); ccy = min(max(ccy, hh), H - hh)
        im = camera(im, z, ccx, ccy)
        im = flash_in(im, T, t0, i)
        im.alpha_composite(VIGN)
        for _, _, lt in labels: SFX.append(("tick", lt))
        labels2(im, T, labels, y0=1215, gap=112)
        last = i == len(SC) - 1
        if last: cta_mascot(im, T, cta_t); cta_card(im, T, cta_t, CTA_WORD)
        if i == 0: im = hook(im, T, HOOK)
        if T >= HOOK_END - 0.2: title2(im, TITLE, T)
        progress(im, T, DUR)
        caption3(im, WORDS, T, hide=(last and T > cta_t) or (i == 0 and T < HOOK_END - 0.3))
        return im.convert("RGB")
    return frame

def render(frame, i, outdir="parts"):
    import subprocess
    os.makedirs(outdir, exist_ok=True)
    t0 = SC[i]; t1 = scene_end(i)
    n = round(t1 * FPS) - round(t0 * FPS); f0 = round(t0 * FPS)
    tmp = f"{outdir}/tmp_{i:02d}.mp4"; out = f"{outdir}/s{i:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(i, (f0 + k) / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)

# ---------- trilha sonora sintetizada ----------
SR = 44100
def soundtrack(frame, narr="narr.mp3", out="final_audio.m4a"):
    SFX.clear()
    for i in range(len(SC)): frame(i, scene_end(i) - 0.05)   # passada seca: coleta eventos
    return _sound_core(narr, out)

def _sound_core(narr="narr.mp3", out="final_audio.m4a", cuts=None, cta=None, marks=(), hook_end=None):
    import subprocess
    cuts = SC[1:] if cuts is None else cuts
    cta = wt(len(SC) - 1, "quer") if cta is None else cta
    ev = sorted(set((k, round(t, 2)) for k, t in SFX if 0 <= t < DUR))
    n = int((DUR + 0.8) * SR); t = np.arange(n) / SR
    mix = np.zeros(n)
    chords = [[220.0, 261.63, 329.63, 392.0], [196.0, 246.94, 293.66, 369.99], [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
    seg = 4.0
    pad = np.zeros(n)
    for ci in range(int(n / SR / seg) + 1):
        a, b = int(ci * seg * SR), min(n, int((ci + 1) * seg * SR + 0.5 * SR))
        if a >= n: break
        tt = t[a:b] - t[a]
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.8)
        for f in chords[ci % 4]:
            pad[a:b] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.5)) * 0.25
    pad *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 8) ** 2
    beat = (np.sin(2 * np.pi * 55 * t) * np.exp(-((t % 0.5) / 0.09))) * 0.5
    mix += 0.035 * pad + 0.05 * beat
    rng = np.random.default_rng(3)
    def add(x, at, g):
        a = int(at * SR); b = min(n, a + len(x))
        if 0 <= a < n: mix[a:b] += g * x[:b - a]
    L = int(0.55 * SR); tw = np.arange(L) / SR
    noise = rng.standard_normal(L)
    sm = np.convolve(noise, np.ones(30) / 30, "same")
    whoosh = (noise - sm) * np.sin(np.pi * tw / tw[-1]) ** 2 * (0.4 + 0.6 * tw / tw[-1])
    whoosh /= np.abs(whoosh).max()
    Lp = int(0.7 * SR); tp = np.arange(Lp) / SR
    pling = (np.sin(2 * np.pi * 1318.5 * tp) + 0.5 * np.sin(2 * np.pi * 1975.5 * tp)) * np.exp(-tp / 0.18)
    Lt = int(0.09 * SR); tk = np.arange(Lt) / SR
    tick = np.sin(2 * np.pi * 880 * tk) * np.exp(-tk / 0.025)
    for s in cuts: add(whoosh, s - 0.2, 0.22)
    last = -9
    for k, at in ev:
        if k == "pling": add(pling, at, 0.16)
        elif k == "tick" and at - last > 0.25: add(tick, at, 0.08); last = at
    if cta < DUR: add(pling, cta, 0.2)
    # ---- efeitos ligados ao que aparece na tela (marcas do fx/scenery) ----
    spans = {}
    for k, at in sorted(marks, key=lambda m: (m[0], m[1])):
        sp = spans.setdefault(k, [])
        if sp and at - sp[-1][1] <= 0.6: sp[-1][1] = at
        else: sp.append([at, at])
    def env(L, a=0.15, r=0.25):
        x = np.ones(L); na, nr = min(L, int(a * SR)), min(L, int(r * SR))
        if na: x[:na] = np.linspace(0, 1, na)
        if nr: x[-nr:] = np.linspace(1, 0, nr)
        return x
    def lowpass(x, k): return np.convolve(x, np.ones(k) / k, "same")
    for a0, a1 in spans.get("impact", []) + spans.get("close", []):
        Lb = int(0.9 * SR); tb = np.arange(Lb) / SR
        boom = np.sin(2 * np.pi * (110 * np.exp(-tb * 4) + 38) * tb) * np.exp(-tb / 0.35)
        boom += 0.35 * lowpass(rng.standard_normal(Lb), 40) * np.exp(-tb / 0.08)
        add(boom / np.abs(boom).max(), a0, 0.33 if [a0, a1] in spans.get("impact", []) else 0.18)
    for a0, a1 in spans.get("wind", []):
        L = int((a1 - a0 + 0.5) * SR)
        if L > 0:
            nz = rng.standard_normal(L); w = lowpass(nz, 9) - lowpass(nz, 90)
            w *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * np.arange(L) / SR)) * env(L, 0.3, 0.4)
            add(w / (np.abs(w).max() + 1e-9), a0, 0.13)
    for a0, a1 in spans.get("rumble", []):
        L = int((a1 - a0 + 0.5) * SR); tr = np.arange(L) / SR
        if L > 0:
            r = lowpass(rng.standard_normal(L), 220) * 6 + 0.5 * np.sin(2 * np.pi * 42 * tr)
            r *= (0.7 + 0.3 * np.sin(2 * np.pi * 3 * tr)) * env(L, 0.3, 0.4)
            add(r / (np.abs(r).max() + 1e-9), a0, 0.16)
    for a0, a1 in spans.get("tremble", []):
        L = int((a1 - a0 + 0.3) * SR); tr = np.arange(L) / SR
        if L > 0: add(np.sin(2 * np.pi * 70 * tr) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tr)) * env(L), a0, 0.07)
    Lc = int(0.05 * SR); tc = np.arange(Lc) / SR
    tk_hi = np.sin(2 * np.pi * 2400 * tc) * np.exp(-tc / 0.008); tk_lo = np.sin(2 * np.pi * 1600 * tc) * np.exp(-tc / 0.008)
    Ld = int(1.0 * SR); td = np.arange(Ld) / SR
    ding = (np.sin(2 * np.pi * 1760 * td) + 0.4 * np.sin(2 * np.pi * 2637 * td)) * np.exp(-td / 0.35)
    for a0, a1 in spans.get("clock", []):
        j = 0; x = a0
        while x <= a1: add(tk_hi if j % 2 == 0 else tk_lo, x, 0.12); x += 0.11; j += 1
        add(ding, a1 + 0.1, 0.2)
    if hook_end:
        Lr = int(1.0 * SR); trr = np.arange(Lr) / SR
        nz = rng.standard_normal(Lr); riser = (nz - lowpass(nz, 20)) * (trr / trr[-1]) ** 2
        riser += 0.5 * np.sin(2 * np.pi * (200 + 600 * trr / trr[-1]) * trr) * (trr / trr[-1]) ** 2
        add(riser / np.abs(riser).max(), hook_end - 1.0, 0.16)
        Lb = int(0.8 * SR); tb = np.arange(Lb) / SR
        add(np.sin(2 * np.pi * (90 * np.exp(-tb * 5) + 45) * tb) * np.exp(-tb / 0.3), hook_end, 0.35)
    fade = np.minimum(1, (t[-1] - t) / 1.0); mix *= fade
    mix = np.clip(mix, -1, 1)
    open("bed.raw", "wb").write((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "bed.raw", "-i", narr,
                    "-filter_complex", "[1:a]aresample=44100,pan=mono|c0=c0[v];[0:a][v]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "192k", out], check=True)
    return len(ev)

# ---------- estilo cinematográfico: planos cortando nas palavras (aprovado em 29/11) ----------
# SHOTS = [(tempo_inicio, fn), ...] em ordem; fn(im, T, t0) desenha o plano (pode devolver uma nova im).
# Use os tempos das palavras para os cortes: tw(i) = início da i-ésima palavra do roteiro.
# Tipos de plano para alternar: CLOSE (rosto do mascote enorme reagindo), ABERTO (cenário + mascote
# fazendo a ação) e OBJETO (relógio, medidor, número, painel grande). Corte a cada 1 a 3 s.
def tw(i): return WORDS[i]["t"]
def find_word(text, occ=0, start=0, prefix=False):
    """índice da occ-ésima palavra IGUAL a `text` (sem pontuação, sem diferenciar maiúsculas),
    a partir de `start`. prefix=True aceita palavras que só começam com `text`."""
    k = 0; t = text.lower().strip('.,"?!:;“”')
    for i in range(start, len(WORDS)):
        wd = WORDS[i]["w"].lower().strip('.,"?!:;“”')
        if wd == t or (prefix and wd.startswith(t)):
            if k == occ: return i
            k += 1
    raise KeyError(text)

def make_film(SHOTS, CTA_WORD, HOOK, END=None, punch=0.08, drift=0.06, cta_at=None, art=None, overlay=False, cta_end=None):
    """CTA_WORD=None (padrão desde 30/11): o último parágrafo é a pergunta do próximo tema e o cartão
    final mostra COMENTA O PRÓXIMO TEMA!; com uma palavra, mostra o formato antigo COMENTE "PALAVRA"."""
    SHOTS = sorted(SHOTS, key=lambda s: s[0])
    if overlay and SHOTS and SHOTS[0][0] > 0: SHOTS[0] = (0.0, SHOTS[0][1])   # sem cartão parado: ação desde o 1º quadro
    starts = [s for s, _ in SHOTS]
    END = END or DUR + 0.6
    try: cta_t = wt(len(SC) - 1, "quer")
    except KeyError: cta_t = min(w["t"] for w in WORDS if w["p"] == len(SC) - 1)
    if cta_at is not None: cta_t = cta_at          # ex.: float('inf') em testes sem final
    def frame(T):
        k = bisect.bisect_right(starts, T) - 1
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if k >= 0:
            t0, fn = SHOTS[k]
            out = fn(im, T, t0); im = out if out is not None else im
            z = 1 + drift * clamp((T - t0) / 3) + punch * (1 - ease_out(clamp((T - t0) / 0.22)))
            im = camera(im, z, W / 2, H / 2)
        im.alpha_composite(VIGN)
        in_cta = T >= cta_t - 0.3 and (cta_end is None or T < cta_end)   # cta_end (02/12): o cartão sai e o vídeo fecha o loop
        if in_cta:
            cta_mascot(im, T, cta_t); cta_card(im, T, cta_t, CTA_WORD)
        if overlay:   # desde 01/12: título por cima da cena, já com ação (o cartão parado fazia a pessoa arrastar)
            if T < OVERLAY_END:
                k_out = 1 - ease(clamp((T - OVERLAY_END + 0.35) / 0.35))
                pop = 1 + 0.12 * (1 - ease_out(clamp(T / 0.25)))
                title_block(im, HOOK, y0=120, sz=118, alpha=k_out, scale=pop)
        elif T < HOOK_END: im = hook(im, T, HOOK, art)
        progress(im, T, END)
        caption3(im, WORDS, T, hide=((not overlay) and T < HOOK_END - 0.3) or (T > cta_t and (cta_end is None or T < cta_end)))
        return im.convert("RGB")
    frame.starts = starts; frame.END = END; frame.cta_t = cta_t; frame.overlay = overlay
    return frame

def render_film(frame, a, b, out):
    """renderiza de a até b segundos (use 2 processos em paralelo com metades e junte com concat)."""
    import subprocess
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(round(a * FPS), round(b * FPS)): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()

def film_soundtrack(frame, narr="narr.mp3", out="final_audio.m4a", step=0.2):
    """trilha + efeitos para make_film. Faz uma passada seca pelo filme (um quadro a cada `step` s)
    e transforma o que aparece em som: whoosh em cada corte, impacto grave nos closes de choque,
    vento nas quedas (speed_lines), ronco na lava, tique-taque no relógio, pling nos contadores,
    tick nas entradas, subida + batida no fim da abertura e ding no CTA."""
    SFX.clear(); _fx.SFX_MARKS.clear()
    T = 0.0
    while T < frame.END: frame(T); T += step
    return _sound_core(narr, out, cuts=frame.starts[1:], cta=frame.cta_t, marks=list(_fx.SFX_MARKS),
                       hook_end=None if getattr(frame, 'overlay', False) else HOOK_END)



# ---------- BIT, o robô explicador (2º personagem, desde 30/11) ----------
# Ele aparece quando a narração (ou a fala dele) explica um termo técnico: entra pulando no canto,
# com um balão "TERMO = definição curta". Use bit_pose para colocá-lo como ator num plano.
from sidekick import bit as _bit

def bit_pose(im, expr, x, y, size, T, rot=0.0, alpha=1.0):
    blink = ((T + x * 0.0017) % 2.7) < 0.1
    spr = _bit(expr, int(round(size / 10) * 10), blink)
    if abs(rot) > 0.5: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    bob = 8 * math.sin(T * 4.2 + x * 0.01)
    paste_c(im, spr, x, y + bob, alpha)
    if size >= 1000: _fx.mark("close", T)

def _bubble(termo, definicao, w=760):
    f1, f2 = font(54), font(46); d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    words, lines, cur = definicao.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d0.textlength(t, font=f2) > w - 80 and cur: lines.append(cur); cur = wd
        else: cur = t
    if cur: lines.append(cur)
    h = 120 + 58 * len(lines)
    lay = Image.new("RGBA", (w + 20, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], 36, fill=(20, 30, 50, 240), outline=(90, 220, 230), width=7)
    d.polygon([(w - 140, 10 + h - 4), (w - 60, 10 + h - 4), (w - 40, h + 64)], fill=(20, 30, 50, 240))
    d.line([(w - 140, 10 + h - 2), (w - 40, h + 64), (w - 60, 10 + h - 2)], fill=(90, 220, 230), width=7)
    d.text((44, 50), termo.upper(), font=f1, fill=(120, 255, 200), anchor="lm")
    for k, ln in enumerate(lines): d.text((44, 112 + k * 58), ln, font=f2, fill=(255, 255, 255), anchor="lm")
    return lay

_BUB = {}
def explica(im, T, t0, termo, definicao, dur=3.2, x=840, y=1290, size=400):
    """Bit entra no canto (x, y) e mostra o balão com o termo e a definição, de t0 até t0+dur.
    O balão fica acima dele (sem cobrir a legenda, que fica em y≈1560)."""
    if T < t0 - 0.05 or T > t0 + dur + 0.35: return
    k_in = ease_out_back(clamp((T - t0) / 0.4)); k_out = 1 - ease(clamp((T - t0 - dur) / 0.35))
    a = clamp(min(k_in * 3, 1) * k_out)
    if a <= 0: return
    SFX.append(("tick", round(t0, 2)))
    bit_pose(im, "explicando", x, y + 300 * (1 - k_in), size * max(0.3, k_out), T, alpha=a)
    key = (termo, definicao)
    if key not in _BUB: _BUB[key] = _bubble(termo, definicao)
    b = _BUB[key]; e = ease_out_back(clamp((T - t0 - 0.15) / 0.4))
    paste_c(im, b, min(W - b.width / 2 - 20, max(b.width / 2 + 20, x - 160)), y - size * 0.28 - b.height / 2, a * clamp(e * 3), max(0.05, e) * k_out)

def pedido(im, T, t0, handle, dur=4.0, y=330):
    """selo 'Pedido de @fulano' no começo do vídeo, quando o tema veio de um comentário."""
    if not (t0 <= T <= t0 + dur): return
    k = ease_out_back(clamp((T - t0) / 0.4)) * (1 - ease(clamp((T - t0 - dur + 0.3) / 0.3)))
    pill(im, f"Pedido de {handle}", W / 2, y, "w", k, 50)

# ---------- print do comentário de quem pediu o tema (desde 01/12) ----------
# Recorte do comentário real (print do TikTok Studio / YouTube Studio; só @ e texto, SEM foto de perfil).
# Entra com pulinho, moldura branca e sombra; ampliado com LANCZOS para ficar legível.
_PRINT = {}
def comentario(im, T, t0, path, dur=3.5, x=W / 2, y=560, width=900):
    if not (t0 - 0.05 <= T <= t0 + dur + 0.3): return
    if path not in _PRINT:
        src = Image.open(path).convert("RGBA")
        s = width / src.width
        src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
        pad = 18; card = Image.new("RGBA", (src.width + 2 * pad, src.height + 2 * pad), (0, 0, 0, 0))
        dc = ImageDraw.Draw(card); dc.rounded_rectangle([0, 0, card.width - 1, card.height - 1], 28, fill=(255, 255, 255, 255))
        m = Image.new("L", src.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, src.width - 1, src.height - 1], 18, fill=255)
        card.paste(src, (pad, pad), m)
        _PRINT[path] = card
    card = _PRINT[path]
    k_in = ease_out_back(clamp((T - t0) / 0.45)); k_out = 1 - ease(clamp((T - t0 - dur) / 0.3))
    a = clamp(min(1, (T - t0) * 4) * k_out)
    if a <= 0: return
    SFX.append(("tick", round(t0, 2)))
    rot = card.rotate(-3 + 1.2 * math.sin(T * 2), resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", rot.size, (0, 0, 0, 0)); sh.putalpha(rot.getchannel("A").point(lambda v: int(v * 0.45 * a)))
    sc = max(0.05, k_in) * k_out
    if sc > 0.06:
        shs = sh.resize((max(1, int(sh.width * sc)), max(1, int(sh.height * sc)))).filter(ImageFilter.GaussianBlur(14))
        im.alpha_composite(shs, (int(x - shs.width / 2 + 16), int(y - shs.height / 2 + 24)))
    paste_c(im, rot, x, y, a, sc)
