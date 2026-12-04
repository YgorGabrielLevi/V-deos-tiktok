# Rotina diária — "E Se...? Ciência" (roda na conversa principal com o Gabriel, desde 03/12)

O Gabriel pediu (03/12) para concentrar tudo numa conversa só. Por isso a rotina não é mais um "scheduled task" que abre
uma sessão nova: todo dia às 7h43 chega um lembrete (send_later) NESTA conversa e você segue os passos abaixo aqui.
Como ele está na mesma conversa, use SendUserMessage + PushNotification para as perguntas e espere a resposta aqui.
MANUTENÇÃO DOS LEMBRETES: no fim de cada rodada, confira com list_triggers (include_completed=false) quantos lembretes
"Rotina diária" ainda faltam; se houver menos de 7, crie com send_later (at: <data>T07:43:00[America/Sao_Paulo],
initiation: human_schedule, name "Rotina diária DD/MM", message: "Rotina diária: leia gerador/ROTINA_DIARIA.md (repositório
/home/claude/v-deos-tiktok, ou o doc do Projeto) e siga para o vídeo de hoje.") até cobrir os próximos 14 dias.

Produza 1 vídeo hoje, de ponta a ponta, para postar às 19h. Crie uma lista de tarefas e vá marcando.

VÍDEO JÁ PRONTO? Primeiro leia o doc do Projeto "videos" gerador/temas_usados.md (Projects project_read). Se ele disser que o vídeo de HOJE já foi produzido (ex.: "02/12 — ... JÁ PRONTO"), NÃO faça outro: pule direto para o passo 7 (relatório) e o passo 8 (pedir ok).

PERSONAGENS (desde 30/11): o mascote amarelo é o "você" da história (narradora: voz Ana, voice_id ORgG8rwdAiMYRug8RJwR). BIT, o robozinho ciano, é o 2º personagem fixo: ele EXPLICA os termos técnicos, com voz própria (Stitchu, voice_id IGmfzACCDHYu8YfQJuVi). Objetivo: fugir da cara de "conteúdo produzido em massa" — cada vídeo tem história, abertura, estrutura e cenários próprios, diálogo entre os personagens e interação real com o público.

FORMATO (01/12): (1) 40 a 50 segundos; (2) ação desde o 1º quadro — make_film(..., overlay=True); (3) final em loop: a última frase da narração leva de volta à primeira.
TOM (01/12): menos infantil. Narração direta, dramática e com consequência real, como trailer: "O meteoro está vindo. E você pode virar pó." Frases curtas, verbos fortes, tensão. Sem gore, sem alarmismo falso; dados reais. O Bit pode ser espirituoso, mas sem falar como criança.
FUNDOS (02/12): nada de fundo de espaço (nebula) fora de tema espacial — cenário do próprio tema, com o roxo do canal como cor dominante.

1. TEMA: leia gerador/temas_usados.md (Linha editorial, aberturas/estruturas já usadas, comentários já usados). Priorize "catástrofes possíveis" e cenários que podem mesmo acontecer, e também cenários curiosos do dia a dia e ficções com ângulo científico. Dados reais, "boa notícia" real perto do fim. NÃO use doenças reais e atuais nem desastres reais recentes ou com vítimas.
PEDIDOS DO PÚBLICO: leia os comentários no YouTube Studio (https://studio.youtube.com/channel/UCi9kcOvc7cfQsCZvYqI_rFA/comments/inbox?filter=%5B%5D) e no TikTok Studio (https://www.tiktok.com/tiktokstudio/comment) pelo navegador do app. Ignore os de uma palavra dos CTAs antigos e os já usados. Escolha UMA sugestão que caiba na linha editorial; guarde o @ e um nome pronunciável. PRINT DO COMENTÁRIO: gere print_comentario.png com PIL imitando o card escuro do YouTube (fundo (15,15,15); Roboto variável /usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf com set_variation_by_axes([peso,100]); @ peso 500 tamanho 40 cor (241,241,241) + " • há X" cinza (170,170,170) tamanho 38; texto peso 400 tamanho 48; ~880 px de largura), SEM foto de perfil. Não responda nem curta comentários.

1b. APROVAÇÃO DO TEMA: antes do roteiro e de qualquer voz, mande (SendUserMessage + PushNotification) o tema (e o @/comentário), o TÍTULO DO YOUTUBE, a abertura/estrutura e o gancho com o número conferido, e pergunte: "Posso fazer o vídeo de hoje com esse tema? Se preferir outro, me diga." Espere o ok explícito.

1c. Depois do ok, acrescente o tema ao doc gerador/temas_usados.md (data, abertura/estrutura, @).

2. ROTEIRO: 520 a 620 caracteres no total (conte com len()), 6 a 8 parágrafos (PARAS), 1 a 3 falas do Bit ("BIT: "). História em 2ª pessoa, no TOM acima. Ordem: gancho com número; (se veio de comentário) "BIT: Esse cenário foi pedido pelo <Nome> nos comentários. Bora ver?"; desenvolvimento com termos explicados; boa notícia real; "BIT: Qual cenário você quer ver? Comenta aí!"; última frase da narração emenda com o gancho (loop). Marque *palavras-chave*. Confira números. Não peça "se inscreve". Não repita a abertura do dia anterior (aberturas: contagem regressiva, plantão "URGENTE", "você acorda e...", "você ganha...", pergunta direta, comparação chocante; estruturas: história contínua, linha do tempo, "3 coisas que aconteceriam"). TÍTULO DO YOUTUBE: começa com "E se", até 50 caracteres, UMA palavra em MAIÚSCULA, sem hashtag/emoji; TÍTULO NA TELA em 2 linhas (~18 caracteres cada).

3. VOZES: account_get_usage antes (precisa de ~700 créditos; se faltar ou plano free, mande o texto para ele gravar e pare). Um flow, DUAS gerações (eleven_v4, generations_count 1, cada uma uma única vez — nunca repita): Ana com a narração (parágrafos separados por linha em branco, sem asteriscos) e Stitchu com as falas do Bit (sem "BIT:").
3b. creative_transcribe_audio (eleven_scribe_v1, mesmo flow, connect_from o node de cada voz; 0 crédito) → stt_ana.json e stt_bit.json.

4. BAIXAR ÁUDIOS pelo navegador do app no PC: navegue até o content_url e rode fetch → blob → <a download="<slug>_ana.mp3"> click, UM arquivo por vez. Confira em C:\Users\ygorg\Downloads com device_list_dir (~4-6 s). Se abrir a janela "Salvar" e o arquivo não aparecer: carregue o skill anthropic-skills:computer-use e clique em "Salvar" pelo controle do computador (autorizado pelo Gabriel em 01/12); se não der, peça para ele clicar. Traga com device_stage_files (ana.mp3, bit.mp3). PC offline → avise e pare.

5. VÍDEO: repositório em /home/claude/v-deos-tiktok (git pull). Leia gerador/COMO_USAR.md inteiro (REGRA FIXA: visual caprichado de art.py, 1 sprite novo por vídeo, guardado em art.py). Pasta própria com script.py, ana.mp3, bit.mp3, stt_*.json: python3 ../dialogo.py ana.mp3 stt_ana.json bit.mp3 stt_bit.json; python3 ../align_stt.py stt.json <duração>. Modelo: gerador/v3/exemplos/tigre_scenes.py. SHOTS desde 0 s, corte a cada 1-2,5 s no início de uma palavra, alternando CLOSE/ABERTO/OBJETO; explica(...) para termos; no pedido, comentario(...) + pedido(...). make_film(SHOTS, None, HOOK=(...), overlay=True, cta_at=<"Qual cenário">, cta_end=<última frase>, art=cena); último plano repete a composição do primeiro. CAPA: cena(im) com o mascote interagindo com o tema e o Bit menor num canto; thumb("<TÍTULO>", "capa.png", art=cena). Grade de quadros de teste antes do render; corrija o que estiver cortado, coberto, ilegível, com faixa preta ou com cara de polígono cru. Render em 2 processos, concat, film_soundtrack, mux. Confira duração e quadros finais.

6. ENTREGA: Desktop\Vídeos TikTok\<Tema>.mp4 e "<Tema> - capa.png" (SendUserFile → file_uuid → device_commit_files); commit + push de videos/<slug>.mp4/.png e gerador/v3/exemplos/<slug>_scenes.py (mensagem terminando com "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"). Não suba o print do comentário.

7. RELATÓRIO DE 48 HORAS: YouTube Studio (Shorts de ~2 dias atrás: views, "continuaram assistindo", duração média, % assistido, onde a retenção cai), TikTok Studio (views, curtidas, comentários; horário de pico), Monetização (inscritos e views qualificadas; metas 500 + 3 mi em 90 dias). Compare formato novo x antigo. 1-2 conclusões práticas. Não apague vídeos.

8. PEDIR OK: relatório + vídeo + capa, TÍTULO DO YOUTUBE, descrição em branco, legenda do TikTok com 4-6 hashtags terminando em "Qual cenário você quer ver?" (+ "Pedido de @fulano 🙌"), duração. Pergunte: "Posso agendar no YouTube Shorts às 19h? No TikTok, você seleciona o arquivo no TikTok Studio e eu publico, ou posta pelo celular." NADA é publicado sem o ok explícito.

9. YOUTUBE (após ok; sem Windsor): upload em https://studio.youtube.com/channel/UCi9kcOvc7cfQsCZvYqI_rFA/videos/upload?d=ud via fetch do raw do GitHub + DataTransfer no input[type=file]; título; descrição em branco; capa pelo input de imagem (procure em shadow roots; URL raw com o hash do commit); "Não é conteúdo para crianças"; "Uso de IA" = "Não"; Programar hoje 19:00 (GMT-03:00); vídeo relacionado = Short mais recente da série; mande o link.

10. TIKTOK (após ok, se ele pedir): TikTok Studio upload; ele escolhe o arquivo e a capa ("Carregar capa"); arraste a capa ~35 px para baixo e salve; legenda; MANTENHA ligado "Conteúdo gerado por IA"; programe 19:00 ou publique; mande o link.
