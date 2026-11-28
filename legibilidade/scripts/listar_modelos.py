#!/usr/bin/env python3
"""Lista os ids de modelos disponiveis na SUA conta de cada provedor (para preencher config/modelos.json).
Uso (PowerShell): $env:GROQ_API_KEY="..." ; python -I scripts\\listar_modelos.py groq"""
import json, os, sys, urllib.error, urllib.request
PROV={"groq":("https://api.groq.com/openai/v1","GROQ_API_KEY"),
      "gemini":("https://generativelanguage.googleapis.com/v1beta/openai","GEMINI_API_KEY"),
      "mistral":("https://api.mistral.ai/v1","MISTRAL_API_KEY"),
      "nvidia":("https://integrate.api.nvidia.com/v1","NVIDIA_API_KEY")}
b,env=PROV[sys.argv[1]]; k=os.environ.get(env) or sys.exit(f"defina {env}")
r=urllib.request.Request(b+"/models",headers={"Authorization":"Bearer "+k,"User-Agent":"Mozilla/5.0 (tcc-juiz)","Accept":"application/json"})
try:
    for m in sorted(x["id"] for x in json.load(urllib.request.urlopen(r,timeout=60))["data"]): print(m)
except urllib.error.HTTPError as e:
    sys.exit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}")
