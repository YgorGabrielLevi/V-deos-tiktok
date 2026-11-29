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
