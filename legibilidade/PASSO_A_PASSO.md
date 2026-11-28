# Passo a passo: rodar o LLM como juiz (Windows / PowerShell)

Faça um provedor de cada vez. Nunca cole chave de API em conversa, arquivo ou GitHub.

## 0. Preparação (uma vez)
1. Descompacte `etapa-legibilidade.zip` e abra o PowerShell **dentro da pasta `legibilidade`**.
2. Confira o Python: `python --version` (você usa 3.13). Não precisa instalar nada: o script só usa a biblioteca padrão.
3. Teste a seco, sem API: `python -I scripts\juiz.py --modelo gpt_oss_120b --dry-run --cenarios 1 --perfis junior --repeticoes 1`
   Deve criar `resultados\chamadas.jsonl` com 4 linhas. **Apague esse arquivo** depois: `del resultados\chamadas.jsonl`.
4. Confirme que você não alterou o gabarito: `Get-FileHash gabaritos\gabaritos.json` deve começar com `47AEC5DC`.

## 1. Criar a chave do Groq
1. Entre em console.groq.com, crie conta, vá em **API Keys** e crie uma chave. Copie na hora (só aparece uma vez).
2. Defina a chave só nesta janela do PowerShell: `$env:GROQ_API_KEY="cole_a_chave_aqui"`
   Ao fechar a janela, a chave some (é o desejado). Se abrir outra, defina de novo.

## 2. Descobrir os ids exatos dos modelos
1. `python -I scripts\listar_modelos.py groq`
2. Anote o id do gpt-oss-120b (provavelmente `openai/gpt-oss-120b`) e de um modelo Qwen.
3. Abra `config\modelos.json` e substitua os valores "CONFIRMAR..." pelos ids exatos (copie e cole, sem alterar).
4. Em `limites_observados`, anote o que o painel do Groq mostra (requisições/dia, tokens/dia) e a data.

## 3. Teste curto (4 chamadas)
`python -I scripts\juiz.py --modelo gpt_oss_120b --cenarios 1 --perfis junior --repeticoes 1`
- Abra `resultados\chamadas.jsonl`: confira `http` = 200, `json_valido` = true e `modelo_retornado` preenchido.
- Se `http` for 429 ou der erro de limite, espere e rode de novo (o script retoma sem repetir o que já fez).
- Se `json_valido` for false, **me envie o arquivo** antes de continuar (ajusto o prompt ou o parser).

## 4. Rodada completa de um modelo
`python -I scripts\juiz.py --modelo gpt_oss_120b`
- São 60 chamadas (5 cenários × 3 perfis × 4 tarefas, 1 repetição). Com limite diário de tokens, pode parar no meio: **basta rodar o mesmo comando no dia seguinte**; ele pula o que já foi feito.
- Não apague nem edite `chamadas.jsonl`.

## 5. Os outros modelos
Repita 1–4 para cada um (Qwen no Groq usa a mesma chave; para o Google, crie a chave em aistudio.google.com e use `$env:GEMINI_API_KEY`, e `python -I scripts\listar_modelos.py gemini`; para o Mistral, `$env:MISTRAL_API_KEY`).
Comandos: `python -I scripts\juiz.py --modelo qwen` e `--modelo gemini_flash` (e `--modelo mistral`, se houver cota).
Meta: pelo menos 3 famílias diferentes. Rode todos com os mesmos parâmetros (já fixos em `config\modelos.json`: temperatura 0, 3 repetições).

## 6. Se for usar o Claude como juiz extra
Manual, pelo app: cole o prompt de cada chamada e anote as respostas no mesmo formato. Combine comigo antes; entra como juiz adicional e a análise será reportada com e sem ele.

## 7. Guardar as evidências
Faça commit (ou guarde uma cópia datada) de: `prompts\`, `config\modelos.json` (sem chaves), `gabaritos\`, `material\`, `avaliacao_humana\` e `resultados\chamadas.jsonl`.

## 8. Enviar para análise
Me envie `resultados\chamadas.jsonl` (e `config\modelos.json` preenchido). Com isso eu escrevo a análise: concordância entre modelos, consistência entre repetições e ordens, compreensão pelo gabarito, comparação com a sua avaliação e as seções de resultados do artigo.

## Problemas comuns
- "defina GROQ_API_KEY": você abriu outra janela; defina a variável de novo.
- HTTP 401: chave errada ou colada com espaço. HTTP 404: id de modelo errado (use o `listar_modelos.py`).
- HTTP 429: limite de uso; espere e rode de novo.
- O script exige `python -I`: não remova o `-I`.
