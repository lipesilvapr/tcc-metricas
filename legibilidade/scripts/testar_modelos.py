#!/usr/bin/env python3
"""Testa varios ids de modelo (mesmo provedor) com uma pergunta curta e mostra: HTTP, tempo, tokens de raciocinio e inicio da resposta.
Um modelo bom para juiz: HTTP 200, poucos segundos, reasoning_tokens baixo (ou 0) e resposta preenchida.
Uso (PowerShell): $env:NVIDIA_API_KEY="..." ; python -I scripts\\testar_modelos.py google/gemma-3-4b-it z-ai/glm-5.3-flash ..."""
import json, os, sys, time, urllib.error, urllib.request
BASE="https://integrate.api.nvidia.com/v1"
chave=os.environ.get("NVIDIA_API_KEY") or sys.exit("defina NVIDIA_API_KEY")
PROMPT='Voce avalia legibilidade de codigo. Em UMA frase, diga se a palavra "assertThat(x).isEqualTo(1)" e facil de ler. Responda somente com JSON: {"facil": true|false, "motivo": "..."}'
for mid in sys.argv[1:]:
    corpo={"model":mid,"messages":[{"role":"user","content":PROMPT}],"temperature":0,"max_tokens":600}
    req=urllib.request.Request(BASE+"/chat/completions",json.dumps(corpo).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+chave,"User-Agent":"Mozilla/5.0 (tcc-juiz)","Accept":"application/json"})
    t=time.time()
    try:
        with urllib.request.urlopen(req,timeout=90) as r:
            j=json.loads(r.read()); u=j.get("usage",{}); rt=(u.get("completion_tokens_details") or {}).get("reasoning_tokens")
            txt=(j["choices"][0]["message"].get("content") or "").replace("\n"," ")[:90]
            print(f"{mid}\n   HTTP 200 em {time.time()-t:.0f}s | tokens saida {u.get('completion_tokens')} | raciocinio {rt} | resposta: {txt!r}",flush=True)
    except urllib.error.HTTPError as e:
        print(f"{mid}\n   HTTP {e.code} em {time.time()-t:.0f}s | {e.read().decode(errors='replace')[:120]!r}",flush=True)
    except Exception as e:
        print(f"{mid}\n   falhou apos {time.time()-t:.0f}s: {e!r}",flush=True)
