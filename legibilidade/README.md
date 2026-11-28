# Etapa de legibilidade (LLM como juiz)

## Material (já extraído)
`material/cenarioN_*/implementacao_{A,B}.txt`: 5 cenários isolados dos repositórios reais (commits em `material/PROVENIENCIA.json`).
A/B é embaralhado (semente 2026); a chave está em `material/CHAVE_NAO_ENVIAR_AO_JUIZ.json`.
Critério de isolamento: o cenário + os ganchos de preparação/limpeza do seu arquivo/classe, sem a implementação de helpers, page objects e clients.

| # | Cenário | Camada | Comparação |
|---|---|---|---|
| 1 | Ciclo de vida do usuário | API | Karate × REST Assured |
| 2 | Login com senha incorreta | API | Karate × REST Assured |
| 3 | Busca de produto parametrizada | API | Karate × REST Assured |
| 4 | Login inválido (parametrizado) | UI | Karate × Cypress |
| 5 | Cadastro completo | UI | Karate × Cypress |

## Como rodar
```
export GROQ_API_KEY=...   # e/ou GEMINI_API_KEY, MISTRAL_API_KEY
python3 -I scripts/juiz.py --modelo gpt_oss_120b            # todos os cenários e perfis (1 repetição, temperatura 0)
python3 -I scripts/juiz.py --modelo gpt_oss_120b --dry-run   # teste sem chamar a API
```
Retomável: se parar por limite de uso, rode o mesmo comando no dia seguinte.

## Rastreabilidade (vai para o artigo)
Cada chamada vira uma linha em `resultados/chamadas.jsonl` com: data/hora UTC, rótulo e família, **modelo pedido e modelo retornado pela API**, temperatura, semente, repetição, cenário, perfil, tipo (absoluta/pareada), ordem, **hash SHA-256 do prompt e do prompt de sistema**, JSON válido, latência, tokens, HTTP, resposta bruta e o gabarito esperado dos itens.
Preencha `limites_observados` em `config/modelos.json` no dia da execução. Os prompts ficam em `prompts/` (versionar no Git antes de rodar).

## Antes de rodar (ordem importa)
1. Revise `gabaritos/gabaritos.json` (rascunho meu) e **congele** (commit/tag) antes de ver qualquer nota.
2. Faça a **sua avaliação humana antes** de ler as respostas dos modelos (mesma rubrica, 3 perfis, ordem embaralhada).
3. Rode os modelos.

## Orçamento de chamadas
Por modelo: 5 cenários × 3 perfis × (2 absolutas + 2 pareadas) = 60 chamadas (1 repetição, temperatura 0).
Cada chamada tem poucos milhares de tokens; em planos com limite diário de tokens (ex.: Groq, ~200 mil/dia por modelo, a confirmar), 180 chamadas podem levar 2–3 dias. O script retoma de onde parou.

## Modelos gratuitos (levantamento de nov/2026, confirmar no painel de cada provedor)
| Provedor | Modelos gratuitos citados | Limite citado | Observação |
|---|---|---|---|
| Google Gemini API | Gemini Flash (3.x), Gemini 2.5 Pro, Gemma 4 | definido por projeto no AI Studio | no plano gratuito, o conteúdo pode ser usado para melhorar produtos Google (OK aqui: código público) |
| Groq | gpt-oss-120b, gpt-oss-20b, Qwen 27B | ~30 req/min, 1.000 req/dia, 200 mil tokens/dia por modelo | limites por modelo |
| Mistral | modelos Mistral no modo gratuito | limites mostrados no painel | cadastro sem cartão |
| OpenRouter | modelos `:free` | 20 req/min e 50 req/dia | lista de modelos muda com frequência; 50/dia é pouco para 180 chamadas |

Sugestão de 3+ famílias: Google (Gemini Flash), OpenAI-OSS (gpt-oss-120b via Groq), Alibaba (Qwen via Groq) e, se houver cota, Mistral. Os ids exatos estão como "CONFIRMAR" em `config/modelos.json`.

## Claude como juiz
Os projetos foram gerados com Claude Sonnet 5.5, então há risco de autopreferência. Se for usado, entra como juiz **adicional** (não como o que define a conclusão), sempre rodando os 3 perfis, e os resultados são reportados **com e sem** ele. Não troque o modelo entre perfis: isso mistura efeito de perfil com efeito de modelo.
Observação: o script usa APIs; Claude pelo app gratuito seria manual (colar prompts), então registre o mesmo conjunto de dados à mão.

## Legibilidade (LLM como juiz): ver legibilidade/README.md