# Playbook de conteúdo – Casa em Fio (fase CRESCIMENTO)

Objetivo agora: alcance e seguidores no nicho crochê de praia. Sem venda até o checkout novo da Kiwify estar no ar
(preço novo do Crochê Verão: R$ 19,90). Até lá: sem preço, sem "link no perfil".

## O que o algoritmo mais pesa (pesquisa dez/2026)
- Instagram: tempo assistido/conclusão, envios por DM por alcance (pesam várias vezes mais que curtidas para chegar em não seguidores), curtidas por alcance. Salvamentos contam muito no feed/carrossel.
- TikTok: retenção nos primeiros segundos e até o fim; comentários e respostas.
=> Todo post precisa de: gancho na 1ª tela, vídeo curto (10–15 s), e um pedido de ação claro (comentar número, marcar/mandar pra amiga, salvar).

## Grade diária
- 12:00 Reel/TikTok de comentário (ranking "qual você usaria?" ou "manda pra amiga").
- 18:00 Carrossel de salvar (lista útil: dicas, tendências, looks) — IG 4:5 e TikTok 9:16 (post de fotos, autoAddMusic).
- 21:00 Reel/TikTok de jogo (A ou B, nota de 0 a 10).
- Stories IG: 09:00 bom dia (Vó Fiinha), 15:00 pergunta "manda 1 / manda 2", 18:15 ou 21:15 chamada para o post.

## Formatos que o motor faz (motor/engine.py)
ranking, ab, nota, carrossel, story. Ver o topo do engine.py para o formato do plano JSON.
Não repetir a mesma foto de capa em dias seguidos. Variar o "nota" ("eu sou do 3").

## Calendário / ganchos sazonais
- 22–31/12: Réveillon de crochê (crochê está entre as apostas de look de virada; peças claras: 01, 07, 10, 11, 14, 17, 18, 21, 23).
- 24–25/12: Natal na praia.
- Jan: férias, "monta sua mala de praia", carnaval a partir de meados de janeiro.

## Fotos disponíveis (motor/assets)
01–20 _modelo/_produto/_detalhe (coleção Crochê Verão), 21–28 _modelo (biquínis e chapéus novos), 21_produto,
poch_pochete_{arco_iris,girassol,lua,minimal,square}, vo_fiinha. Todas ilustrativas (IA): o motor põe a etiqueta.
Nomes: 01 cortininha, 02 top faixa, 03 triangular, 04 calcinha ajustável, 05 top+hot pants, 06 saia pareô curta, 07 saia pareô longa,
08 canga, 09 saia de tela, 10 saída com franjas, 11 vestido de tela curto, 12 vestido longo, 13 vestido frente única, 14 kaftan (só _produto),
15 túnica, 16 cropped frente única, 17 blusa de tela, 18 kimono, 19 bolsa de praia, 20 chapéu bucket, 21 bandeau com argola,
22 costas cruzadas, 23 triângulo com franjas, 24 asa-delta, 25 argolas laterais, 26 chapéu aba larga, 27 viseira, 28 panamá.

## Regras fixas
- Não escrever "IA" na imagem nem na legenda. Divulgação SÓ pelo rótulo oficial: isAiGenerated (Instagram/Facebook) e isAigc (TikTok) = true sempre que houver foto de IA (obrigatório desde 02/12/2026; sem isso o post sai das recomendações).
- Vó Fiinha é personagem virtual: dizer isso quando ela aparece.
- Sem promessa de renda, depoimento inventado, contagem regressiva, "de/por", palavra "receita". Dicas técnicas só se forem corretas.
