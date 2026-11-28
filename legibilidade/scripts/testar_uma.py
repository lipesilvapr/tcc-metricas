#!/usr/bin/env python3
"""Faz UMA chamada simples a um modelo e mostra o tempo e a resposta. Nao grava nada.
Uso (PowerShell, com a chave definida): python -I scripts\\testar_uma.py nvidia_mistral"""
import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path
R=Path(__file__).resolve().parent.parent
cfg=json.loads((R/"config/modelos.json").read_text(encoding="utf-8"))
m=next(x for x in cfg["modelos"] if x["rotulo"]==sys.argv[1])
chave=os.environ.get(m["chave_env"]) or sys.exit(f"defina {m['chave_env']}")
corpo={"model":m["id"],"messages":[{"role":"user","content":"Responda apenas com o JSON {\"ok\": true}"}],"temperature":0,"max_tokens":200}
req=urllib.request.Request(m["base_url"]+"/chat/completions",json.dumps(corpo).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+chave,"User-Agent":"Mozilla/5.0 (tcc-juiz)","Accept":"application/json"})
t=time.time(); print("enviando (espera ate 120 s)...",flush=True)
try:
    with urllib.request.urlopen(req,timeout=120) as r: print("HTTP",r.status,"em",round(time.time()-t,1),"s\n",r.read().decode()[:500])
except urllib.error.HTTPError as e: print("HTTP",e.code,"em",round(time.time()-t,1),"s\n",e.read().decode(errors="replace")[:500])
except Exception as e: print("falhou apos",round(time.time()-t,1),"s:",repr(e))
