# align_stt.py — alinha as palavras do roteiro (script.py) aos tempos EXATOS da
# transcrição da ElevenLabs (creative_transcribe_audio -> transcripts[0].words).
# Uso: python3 ../align_stt.py stt.json DUR   (stt.json = lista [{"text","start","end"}])
# Saída: align.json com words [{w,h,t,e,p}], scenes (início de cada parágrafo) e dur.
import re, json, sys, difflib, unicodedata
exec(open('script.py').read())

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', s)

# tokens do roteiro (mesma regra de destaque *palavra* do align.py)
toks = []
import os
for pi, p in enumerate(PARAS):
    hl = False
    p = re.sub(r'^\s*BIT:\s*', '', p, flags=re.I)   # falas do Bit (dialogo.py)
    for w in p.split():
        n = w.count('*'); clean = w.replace('*', '')
        if n == 2: toks.append((clean, True, pi)); continue
        if n == 1:
            toks.append((clean, True, pi)); hl = not hl; continue
        toks.append((clean, hl, pi))

stt = json.load(open(sys.argv[1]))
stt = [x for x in stt if x.get('type', 'word') == 'word']
DUR = float(sys.argv[2])
a = [norm(t[0]) for t in toks]; b = [norm(x['text']) for x in stt]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
T = [None] * len(toks); Ee = [None] * len(toks)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            T[i1 + k] = stt[j1 + k]['start']; Ee[i1 + k] = stt[j1 + k]['end']
    elif tag == 'replace':  # ex.: "38" no roteiro x "trinta e oito" na fala
        s0, s1 = stt[j1]['start'], stt[j2 - 1]['end']
        for k in range(i2 - i1):
            T[i1 + k] = s0 + (s1 - s0) * k / (i2 - i1); Ee[i1 + k] = s0 + (s1 - s0) * (k + 1) / (i2 - i1)
# preenche o que sobrou por interpolação
for i in range(len(T)):
    if T[i] is None:
        prev = next((T[j] for j in range(i - 1, -1, -1) if T[j] is not None), 0.0)
        nxt = next((T[j] for j in range(i + 1, len(T)) if T[j] is not None), DUR)
        T[i] = (prev + nxt) / 2; Ee[i] = T[i] + 0.2
matched = sum(1 for t in sm.get_opcodes() if t[0] == 'equal' for _ in range(t[2] - t[1]))
words = [{'w': w, 'h': h, 't': round(t, 3), 'e': round(e, 3), 'p': p} for (w, h, p), t, e in zip(toks, T, Ee)]
scenes = []
for pi in range(len(PARAS)):
    t0 = min(w['t'] for w in words if w['p'] == pi)
    scenes.append(0.0 if pi == 0 else round(max(0, t0 - 0.15), 3))
bitp = json.load(open('bit_paras.json')) if os.path.exists('bit_paras.json') else []
json.dump({'words': words, 'scenes': scenes, 'dur': DUR, 'bit_paras': bitp}, open('align.json', 'w'), ensure_ascii=False, indent=0)
print(f'{len(words)} palavras, {matched} casadas exatamente com a transcrição')
for pi, s in enumerate(scenes): print(pi + 1, s, PARAS[pi][:40])
