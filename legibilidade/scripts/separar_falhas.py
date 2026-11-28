#!/usr/bin/env python3
"""Move de chamadas.jsonl para falhas_antigas.jsonl as linhas que NAO deram HTTP 200 com JSON valido (mantem copia de seguranca).
Uso: python -I scripts\\separar_falhas.py"""
import json, shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent/"resultados"; log=R/"chamadas.jsonl"
shutil.copy(log, R/"chamadas_BACKUP.jsonl")
ok,ruim=[],[]
for l in log.read_text(encoding="utf-8").splitlines():
    d=json.loads(l); (ok if d.get("http")==200 and d.get("json_valido") else ruim).append(l)
log.write_text("\n".join(ok)+("\n" if ok else ""),encoding="utf-8")
with open(R/"falhas_antigas.jsonl","a",encoding="utf-8") as f: f.write("\n".join(ruim)+("\n" if ruim else ""))
print(f"mantidas {len(ok)} validas (HTTP 200 e JSON valido); movidas {len(ruim)} falhas. Backup em chamadas_BACKUP.jsonl")
