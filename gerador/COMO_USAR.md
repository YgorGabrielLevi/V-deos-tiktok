# Gerador de vídeos "O que acontece se..." (TikTok)

Arquivos: script.py (PARAS = parágrafos da narração, *palavra* = destaque amarelo),
align.py (alinha palavras ao áudio por pausas), lib.py (fundo, esferas, etiquetas, legendas),
scenes.py (uma função por cena; trocar a cada tema), render.py (renderiza uma cena).

Passos:
1. Escrever script.py com 11 parágrafos (gancho com número ... CTA "Comente X").
2. Gerar voz no ElevenLabs (eleven_v4, voz ORgG8rwdAiMYRug8RJwR, generations_count 1) e obter narr.mp3.
3. ffmpeg -i narr.mp3 -af silencedetect=noise=-35dB:d=0.18 -f null - 2>&1 | grep -oE "silence_(start|end): [0-9.]+" | paste - - | awk '{print $2, $4, $4-$2}' > sil.txt
4. Ajustar DUR em align.py para a duração do áudio; python3 align.py
5. Escrever as cenas em scenes.py (labels com wt(parágrafo, 'palavra')); testar quadros com frame(i,T).save().
6. mkdir -p parts; seq 0 10 | xargs -P 2 -I{} python3 render.py {}
7. concat (-c copy) + áudio (-map 0:v -map 1:a -c:v copy -c:a aac) -> vídeo final.
8. Salvar em Área de Trabalho\Vídeos TikTok\<tema>.mp4

## Legendas sincronizadas (desde 29/11)
- Depois de gerar a voz, transcreva o mesmo nó com ElevenLabs `creative_transcribe_audio`
  (model_id eleven_scribe_v1, flow_id da voz, connect_from = node_id da voz; custa 0 crédito).
- Salve `transcripts[0].words` (text, start, end) como `stt.json` na pasta do vídeo e rode
  `python3 ../align_stt.py stt.json <DUR>` (no lugar de silencedetect + align.py).
  Isso dá o tempo exato de início e fim de cada palavra e o início exato de cada cena.
- O motor (lib2.caption3, usado pelo v3/engine.py) mostra frases de até 3 palavras,
  quebradas na pontuação/pausas, com caixa amarela na palavra falada (verde se for *palavra-chave*),
  contorno grosso e sombra.

## Mascote, abertura e capa (desde 29/11)
- `v3/mascot.py`: mascote fixo da série (bolinha amarela com antena em "?"), expressões
  `choque`, `curioso`, `feliz`. Use `mascot(expr, tamanho)` nas cenas para ele reagir.
- Abertura automática: nos primeiros 2,3 s o quadro 0 mostra o mascote em choque enchendo a tela e o
  título em 2 linhas (`make_frame(..., HOOK=("LINHA 1", "LINHA 2"))`; sem HOOK, divide o TÍTULO).
- Final: o mascote comemora acima do cartão COMENTE "<palavra>".
- Capa em série: `thumb("E SE ... ?", "capa.png", art=cena)` — mesmo fundo roxo, título em 2 linhas e selo.
  Suba no campo Miniatura do YouTube Studio e use como capa no TikTok.
- **Regra (30/11, pedido do Gabriel): toda capa tem um elemento do vídeo.** `art(im)` desenha o mascote
  interagindo com o tema, como uma prévia do que vai acontecer (ex.: sendo sugado pelo buraco negro, esticado,
  com riscos de movimento). Nunca deixar as capas todas iguais. Modelo: `v3/exemplos/capa_buraco_negro.py`.

## Regras de postagem (guia "Como postar Shorts feitos com IA", Matheus Celtic)
- YouTube: título começa com "E se", até 50 caracteres, uma palavra em MAIÚSCULA, sem hashtag;
  descrição em branco; nenhuma tag; capa própria; vídeo relacionado = outro Short da série;
  "Uso de IA" = Sim (voz sintética realista); horário fixo (12h e 19h).
- 48 h depois: ver "continuaram assistindo" (meta 75%), duração média e onde a curva cai; não apagar Short travado.

## Estilo cinematográfico (aprovado em 29/11) — o padrão a partir de agora
Referência: Shorts de "história com protagonista" (ex.: "1000 FPS… mas o PC só liga por 15 MINUTOS").
- Modelo: `v3/exemplos/cinematico_tunel.py` (copie como scenes.py). Motor: `make_film(SHOTS, CTA, HOOK)`,
  `render_film(frame, a, b, out)` (2 processos com metades), `film_soundtrack(frame)`.
- SHOTS = [(início, fn)], cortes nas palavras: `w("palavra", ocorrência)` usa `find_word` (palavra exata).
- Corte a cada 1 a 3 s, alternando: CLOSE (rosto do mascote enorme, ~1500 px, reagindo),
  ABERTO (cenário + mascote fazendo a ação: caindo, correndo, olhando) e OBJETO (relógio, medidor,
  número contando, painel, comparação). Nunca repetir o mesmo cenário em 2 planos seguidos.
- O mascote é o "você" da narração: `mascot_pose(im, expr, x, y, tamanho, T, rot, stretch, shake)`
  com expressões choque/curioso/feliz/rindo/nervoso/determinado; ele pisca e respira sozinho.
- Cenários prontos (`v3/scenery.py`): nebula(), earth(), atmosphere(), dusk(), strata(), tower(),
  digital_clock(... countdown=True para contagem regressiva vermelha), big_panel(linhas).
- Efeitos (`v3/fx.py`): lava_disc, heat_haze, speed_lines, debris, gauge, drops, rock_strip, fbm/colormap
  para criar cenários novos (oceano, cidade, laboratório, céu...) com textura e luz.

## Efeitos sonoros automáticos (desde 29/11)
`film_soundtrack(frame)` faz uma passada pelo filme e cria o som a partir do que aparece na tela:
whoosh em cada corte · impacto grave em close do mascote (choque/nervoso) · vento enquanto houver
`speed_lines` · ronco grave com `lava_disc` · tremor com `shake` · tique-taque + ding no `digital_clock` ·
pling nos `counter` · tick nos `pop` · subida + batida no fim da abertura · ding no CTA. Para um som novo,
chame `fx.mark("tipo", T)` na cena e trate o tipo em `_sound_core`.
