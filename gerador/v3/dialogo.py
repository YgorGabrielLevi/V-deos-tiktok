# dialogo.py — junta a narração (voz da Ana) e as falas do BIT (voz do Stitchu) num só narr.mp3 + stt.json.
# No script.py, as falas do Bit são parágrafos que começam com "BIT: ".
# A voz da Ana é gerada com os parágrafos normais e a do Bit com os parágrafos "BIT:" (sem o prefixo),
# cada uma numa geração só (separando parágrafos por linha em branco), e cada uma transcrita (0 crédito).
# Uso (na pasta do vídeo):
#   python3 ../dialogo.py ana.mp3 stt_ana.json bit.mp3 stt_bit.json
# Saída: narr.mp3, stt.json (tempos já no áudio final) e bit_paras.json (índices dos parágrafos do Bit).
# Depois siga normal: python3 ../align_stt.py stt.json <DUR>.
import re, json, sys, difflib, unicodedata, subprocess
exec(open('script.py').read())

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', s)

def is_bit(p): return p.strip().upper().startswith('BIT:')
def clean(p): return re.sub(r'^\s*BIT:\s*', '', p, flags=re.I).replace('*', '')

def para_spans(paras, stt):
    """[(início, fim)] de cada parágrafo dentro do áudio da sua voz."""
    toks = [(norm(w), pi) for pi, p in enumerate(paras) for w in clean(p).split() if norm(w)]
    words = [x for x in stt if x.get('type', 'word') == 'word']
    b = [norm(x['text']) for x in words]
    T = [None] * len(toks); E = [None] * len(toks)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [t for t, _ in toks], b, autojunk=False).get_opcodes():
        if tag in ('equal', 'replace'):
            for k in range(i2 - i1):
                j = j1 + min(k, j2 - j1 - 1) if j2 > j1 else None
                if j is not None: T[i1 + k] = words[j]['start']; E[i1 + k] = words[j]['end']
    spans = []
    for pi in range(len(paras)):
        ts = [T[i] for i, (_, p) in enumerate(toks) if p == pi and T[i] is not None]
        es = [E[i] for i, (_, p) in enumerate(toks) if p == pi and E[i] is not None]
        spans.append((min(ts), max(es)))
    return spans, words

ana_mp3, ana_stt, bit_mp3, bit_stt = sys.argv[1:5]
ana_p = [p for p in PARAS if not is_bit(p)]; bit_p = [p for p in PARAS if is_bit(p)]
sa, wa = para_spans(ana_p, json.load(open(ana_stt)))
sb, wb = para_spans(bit_p, json.load(open(bit_stt)))
GAP, PRE, POST = 0.22, 0.04, 0.12
out_words, parts, t = [], [], 0.0
ia = ib = 0
for pi, p in enumerate(PARAS):
    if is_bit(p): (s, e), src, ws = sb[ib], bit_mp3, wb; ib += 1
    else: (s, e), src, ws = sa[ia], ana_mp3, wa; ia += 1
    a0, a1 = max(0, s - PRE), e + POST
    parts.append((src, a0, a1))
    for w in ws:
        if s - 0.01 <= w['start'] and w['end'] <= e + 0.01:
            out_words.append({'text': w['text'], 'start': round(w['start'] - a0 + t, 3), 'end': round(w['end'] - a0 + t, 3)})
    t += (a1 - a0) + GAP
# corta e junta com ffmpeg (mesma taxa/mono para as duas vozes)
fc, inputs = [], []
for k, (src, a0, a1) in enumerate(parts):
    inputs += ['-i', src]
    fc.append(f'[{k}:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,aresample=44100,pan=mono|c0=c0,apad=pad_dur={GAP}[s{k}]')
fc.append(''.join(f'[s{k}]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1[a]')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[a]', '-c:a', 'libmp3lame', '-b:a', '160k', 'narr.mp3'], check=True)
json.dump(out_words, open('stt.json', 'w'), ensure_ascii=False)
json.dump([i for i, p in enumerate(PARAS) if is_bit(p)], open('bit_paras.json', 'w'))
print(f'{len(parts)} trechos ({len(bit_p)} do Bit), {len(out_words)} palavras, ~{t:.1f} s')
