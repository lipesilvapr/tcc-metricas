# Resumo da analise de legibilidade (repeticao 1, juizes finais)

Juizes: gpt_oss_120b, qwen, nvidia_minimax + avaliacao humana (autor). Notas validas: gpt_oss_120b=120/120, qwen=120/120, nvidia_minimax=120/120, humano=120/120.

## Diferenca de nota (Karate menos a outra ferramenta), media dos 4 criterios, por cenario e perfil

| modelo | perfil | Karate maior | empate | Karate menor |
|---|---|---|---|---|
| gpt_oss_120b | junior | 2 | 2 | 1 |
| gpt_oss_120b | senior | 2 | 1 | 2 |
| gpt_oss_120b | negocio | 1 | 3 | 1 |
| qwen | junior | 1 | 1 | 3 |
| qwen | senior | 1 | 2 | 2 |
| qwen | negocio | 0 | 2 | 3 |
| nvidia_minimax | junior | 1 | 2 | 2 |
| nvidia_minimax | senior | 2 | 2 | 1 |
| nvidia_minimax | negocio | 1 | 3 | 1 |
| humano | junior | 1 | 2 | 2 |
| humano | senior | 3 | 0 | 2 |
| humano | negocio | 4 | 0 | 1 |

(5 cenarios por celula; descritivo, sem teste de hipotese.)

## Concordancia

- Krippendorff alfa (ordinal), 3 modelos: **0.40**
- Krippendorff alfa (ordinal), 3 modelos + humano: **0.15**
- alfa humano x gpt_oss_120b: -0.18
- alfa humano x qwen: -0.03
- alfa humano x nvidia_minimax: -0.14

| par | Spearman (120 notas) | diferenca absoluta media | mesma nota | diferenca <= 1 |
|---|---|---|---|---|
| humano x gpt_oss_120b | 0.19 | 1.21 | 0.29 | 0.65 |
| humano x qwen | 0.11 | 1.15 | 0.33 | 0.65 |
| humano x nvidia_minimax | 0.22 | 1.2 | 0.28 | 0.68 |
| gpt_oss_120b x qwen | 0.36 | 0.49 | 0.62 | 0.9 |
| gpt_oss_120b x nvidia_minimax | 0.53 | 0.19 | 0.82 | 0.99 |
| qwen x nvidia_minimax | 0.46 | 0.45 | 0.63 | 0.92 |

Spearman do humano por criterio e por perfil (media dos 3 modelos como referencia):

| recorte | Spearman |
|---|---|
| criterio clareza_intencao | -0.14 |
| criterio ruido_tecnico | 0.15 |
| criterio rastreabilidade_verificacoes | 0.05 |
| criterio esforco_leitura | -0.10 |
| perfil junior | 0.40 |
| perfil senior | 0.14 |
| perfil negocio | 0.39 |

## Preferencia pareada

| juiz | consistente nas 2 ordens | prefere Karate | outra | empate/indef. | concorda com o humano (15) |
|---|---|---|---|---|---|
| gpt_oss_120b | 11/15 | 6 | 5 | 4 | 8/15 |
| qwen | 12/15 | 3 | 9 | 3 | 8/15 |
| nvidia_minimax | 14/15 | 9 | 5 | 1 | 7/15 |
| humano | - | 7 | 5 | 3 | - |

(Resposta inconsistente entre as duas ordens conta como empate. Vies de posicao: ver contagem abaixo.)
- gpt_oss_120b: escolheu a 1a apresentada 19x e a 2a 11x (de 30).
- qwen: escolheu a 1a apresentada 16x e a 2a 14x (de 30).
- nvidia_minimax: escolheu a 1a apresentada 16x e a 2a 14x (de 30).

## Compreensao (itens do gabarito)

| juiz | ferramenta | acerto | erro | nao_da_para_saber |
|---|---|---|---|---|
| gpt_oss_120b | karate | 110/114 (96%) | 0 | 4 |
| gpt_oss_120b | restassured | 63/69 (91%) | 3 | 3 |
| gpt_oss_120b | cypress | 42/45 (93%) | 0 | 3 |
| qwen | karate | 114/114 (100%) | 0 | 0 |
| qwen | restassured | 63/69 (91%) | 2 | 4 |
| qwen | cypress | 43/45 (96%) | 0 | 2 |
| nvidia_minimax | karate | 110/114 (96%) | 0 | 4 |
| nvidia_minimax | restassured | 62/69 (90%) | 4 | 3 |
| nvidia_minimax | cypress | 40/45 (89%) | 0 | 5 |

Erros por item (itens que mais de um juiz errou):

- cenario 2, impl. B (restassured), item 6 (esperado sim): 9 erro(s)
- cenario 3, impl. A (restassured), item 2 (esperado sim): 9 erro(s)
- cenario 5, impl. B (cypress), item 4 (esperado sim): 8 erro(s)
- cenario 5, impl. A (karate), item 3 (esperado sim): 5 erro(s)
- cenario 1, impl. B (karate), item 9 (esperado sim): 3 erro(s)
- cenario 1, impl. A (restassured), item 7 (esperado sim): 1 erro(s)
- cenario 4, impl. A (cypress), item 2 (esperado nao): 1 erro(s)
- cenario 5, impl. B (cypress), item 5 (esperado sim): 1 erro(s)

## Verbosidade (tamanho do codigo x nota media)

- gpt_oss_120b: Spearman(tamanho em caracteres, nota media) = -0.45 (10 implementacoes)
- qwen: Spearman(tamanho em caracteres, nota media) = 0.21 (10 implementacoes)
- nvidia_minimax: Spearman(tamanho em caracteres, nota media) = -0.10 (10 implementacoes)
- humano: Spearman(tamanho em caracteres, nota media) = -0.15 (10 implementacoes)

Tamanho em caracteres: c1A(restassured)=1913; c1B(karate)=1561; c2A(karate)=545; c2B(restassured)=1069; c3A(restassured)=598; c3B(karate)=456; c4A(cypress)=872; c4B(karate)=696; c5A(karate)=1750; c5B(cypress)=923

Kappa ponderado (quadratico) do humano contra a mediana dos 3 modelos, por criterio:

| criterio | kappa |
|---|---|
| clareza_intencao | -0.08 |
| ruido_tecnico | 0.02 |
| rastreabilidade_verificacoes | 0.00 |
| esforco_leitura | -0.04 |

Spearman do humano contra a media dos 3 modelos: 0.21 (120 notas); -0.07 (30 unidades)