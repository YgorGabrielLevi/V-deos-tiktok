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

## BIT, aberturas variadas e "pedido de @" (desde 30/11, pedidos do Gabriel)
- **Bit** (`v3/sidekick.py`, `bit(expr, size)`; expressões explicando/feliz/alerta/pensando): robozinho ciano que
  EXPLICA os termos técnicos. Fala com a voz **Stitchu** (ElevenLabs voice_id `IGmfzACCDHYu8YfQJuVi`, masculina jovem e caricata, escolhida pelo Gabriel); a narradora
  continua com a Ana (`ORgG8rwdAiMYRug8RJwR`). No script.py, falas do Bit são parágrafos que começam com `BIT: `
  (1 a 3 por vídeo, curtas). Gere 2 vozes (uma geração cada: Ana com os parágrafos normais, Stitchu com os do Bit,
  separados por linha em branco), transcreva as duas (0 crédito) e junte com
  `python3 ../dialogo.py ana.mp3 stt_ana.json bit.mp3 stt_bit.json` → narr.mp3, stt.json, bit_paras.json;
  depois `align_stt.py` normal (ele lê bit_paras.json; no engine fica `BIT_P`).
- Na tela: `explica(im, T, t0, "TERMO", "definição curta")` mostra o Bit no canto inferior direito com o balão
  (deixe o mascote na metade de cima/esquerda nesse plano para o balão não cobrir). `bit_pose(...)` põe o Bit como ator.
- **Final**: o último parágrafo é uma pergunta ("Qual cenário você quer ver no próximo vídeo? Comenta aí, que eu
  escolho uma de vocês!" — "cenário", não "catástrofe": o canal não é só de catástrofes) e `make_film(SHOTS, None, HOOK=...)` mostra o cartão COMENTA O PRÓXIMO TEMA!.
- **Pedido de @** (desde 01/12): se o tema veio de um comentário, logo DEPOIS do gancho (2º parágrafo) entra uma fala
  do Bit agradecendo, com o nome em forma pronunciável (ex.: "BIT: Esse cenário foi pedido pelo Lucas nos comentários.
  Valeu, Lucas! Bora ver?"), e na tela `pedido(im, T, t_da_fala, "@lucas_2009xx")` mostra o @ exato.
- **Aberturas**: alternar entre contagem regressiva, plantão de notícia, "você acorda e...", pergunta direta e
  comparação chocante; e estruturas (história contínua, linha do tempo minuto/hora/dia, "3 coisas que aconteceriam").
  Anotar no doc temas_usados qual abertura/estrutura foi usada para não repetir em dias seguidos.
- Prévia aprovada: `v3/exemplos/bit_demo.py`.
- **Print do comentário** (desde 01/12, pedido do Gabriel): durante a fala do Bit que agradece quem pediu, mostre o
  recorte real do comentário com `comentario(im, T, t0, "print_comentario.png")` (moldura branca, pulinho, sombra).
  Como tirar: no navegador do app, abra o comentário no TikTok Studio/YouTube Studio, rode
  `document.body.style.zoom='200%'`, role até ele, use computer `zoom` na região só com o @ e o TEXTO (sem a foto de
  perfil — pode ser menor de idade), volte o zoom para '100%'. O arquivo do print fica no caminho que o resultado da
  ferramenta mostra ("source: .../tool-results/...jpg"); recorte com PIL se precisar. Prévia: `v3/exemplos/print_demo.py`.
- **Abertura com a cena da capa** (desde 01/12): `make_film(SHOTS, None, HOOK=(...), art=cena)` — passe a MESMA função
  `cena(im)` usada em `thumb(..., art=cena)`; o quadro 0 (o que aparece no feed) mostra a cena do vídeo com o título,
  em vez do mascote genérico.
- **Bit em todas as capas** (pedido do Gabriel, 30/11): a `cena(im)` da capa/abertura sempre tem o Bit junto do
  mascote (menor, no canto, reagindo ou apontando para o elemento do tema) — use `bit_pose` ou `paste_c(im, bit(expr, size), x, y)`.

## Visual caprichado: `v3/art.py` (desde 01/12, pedido do Gabriel: "menos polígono, mais imagem")
- **REGRA FIXA (Gabriel, 01/12): todo vídeo daqui pra frente mantém esse padrão de animação (o do meteoro) e tenta
  ficar um pouco melhor a cada vídeo.** A cada vídeo, crie pelo menos 1 sprite novo caprichado para o tema (em numpy
  ou com `ss`) e guarde em `art.py` para reaproveitar; olhe os quadros de teste procurando o que ainda parece
  "polígono cru" e refaça antes do render.
- Nada de polígonos crus nem triângulos esticados. Use os sprites de `art.py`: `meteor_hd` (fogo com turbulência,
  rocha com crateras, frente em brasa, faíscas), `rock_hd(cold=True)` (asteroide), `big_wave` (onda quebrando com tubo,
  espuma e respingos), `crater_scene` (relevo e lava em numpy), `sauropod` e `palm` (silhuetas lisas com textura e luz de
  borda), `bomb_icon`, `plant_hd`, `dart_ship`, `glow`.
- Para desenhos novos: `ss(w, h, draw)` desenha em 3x e reduz (bordas lisas), `tube` faz formas que afinam, `shade_mask`
  pinta com degradê + textura. Modelo: `v3/exemplos/meteoro_scenes.py`.
- **Começo com ação** (desde 01/12, para segurar quem arrasta): `make_film(..., overlay=True)` — sem cartão parado; o
  1º plano começa em 0 s e o título aparece por cima da ação por `OVERLAY_END` (2 s). A capa continua separada (`thumb`).

## Loop no final + tigre (02/12)
- `make_film(..., cta_at=<início do "Qual cenário">, cta_end=<início da última frase>)`: o cartão "COMENTA O PRÓXIMO TEMA!"
  some em `cta_end` e o último plano volta à cena de abertura (loop). Exemplo: `v3/exemplos/tigre_scenes.py`.
- `art.py` ganhou `tiger_hd(w, cub, pose)` (perfil: stand/crouch/pounce/walk, filhote ou adulto) e `tiger_face(s, snarl, glow_eyes)`
  (cara de frente), com contorno escuro (`_edge_dark`) e listras que afinam (`_stripe`).
- Print do comentário: gerado com PIL imitando o card escuro do YouTube (só @ e texto, sem foto) — ver o passo 1 da rotina.
- Fundos (Gabriel, 02/12): NÃO usar o fundo de espaço (nebula) quando o tema não é espacial — use um cenário do próprio tema
  (ex.: a sala desfocada `casa()` no tigre), mantendo o roxo como cor dominante do canal. Nada de capim feito de riscos:
  para natureza use camadas lisas com textura (`forest_layers` no tigre). Quem sai de uma caixa fica ATRÁS da frente dela
  (`gift_box(..., inside=...)`).

## Chuva (03/12)
- `art.py` ganhou sprites de chuva: `rain_layer` (3 profundidades rolando), `splashes`, `flood_water` (enchente em numpy:
  barro/mar/noite, ondulação, reflexo, espuma, anéis dos pingos), `bueiro_hd` + `geyser` (jatos em arco), `house_hd`,
  `umbrella_hd`, `rain_gauge`, `bottle_hd`, `window_rain` (vidro com gotas escorrendo) e `lightning`. Exemplo: `v3/exemplos/chuva_scenes.py`.
- Se o áudio passar de 50 s, acelere a narração juntada com `atempo` (ex.: 1,06) e divida os tempos do stt.json pelo mesmo fator antes do align_stt.
- Se o navegador do app não baixar o mp3 (janela de "Salvar" sem ninguém para clicar): na página do content_url, rode
  fetch → base64 em `window._b64` e devolva em pedaços de 150 mil caracteres (`window._b64.slice(a, b)`); o resultado grande
  vai para um arquivo em tool-results, de onde dá para juntar e decodificar com python.
