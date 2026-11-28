#!/usr/bin/env python3
"""Confere a execucao: por modelo, quantas chamadas validas da repeticao 1 (esperado 60), faltantes, invalidas, modelo retornado.
Uso: python -I scripts\\conferir.py"""
import json, collections as c
from pathlib import Path
R=Path(__file__).resolve().parent.parent
cfg=json.loads((R/"config/modelos.json").read_text(encoding="utf-8"))
esperado=set()
for n in "12345":
    for pf in ("junior","senior","negocio"):
        for t,i in [("abs","A"),("abs","B"),("par","AB"),("par","BA")]: esperado.add(f"1|{n}|{pf}|{t}|{i}")
d=[json.loads(l) for l in (R/"resultados/chamadas.jsonl").read_text(encoding="utf-8").splitlines()]
fal=R/"resultados/falhas.jsonl"; nf=len(fal.read_text(encoding="utf-8").splitlines()) if fal.exists() else 0
for m in cfg["modelos"]:
    x=[r for r in d if r["rotulo"]==m["rotulo"]]
    if not x: print(f"[{m['rotulo']}] sem chamadas ainda"); continue
    r1=[r for r in x if r["repeticao"]==1]
    ok={r["chave"].split("|",1)[1] for r in r1 if r["http"]==200 and r["json_valido"]}
    inv=[r for r in r1 if not(r["http"]==200 and r["json_valido"])]
    falt=sorted(esperado-ok)
    print(f"[{m['rotulo']}] rep1 validas: {len(ok & esperado)}/60 | invalidas no log: {len(inv)} | faltam: {len(falt)}")
    print("   modelo retornado:",dict(c.Counter(r["modelo_retornado"] for r in x)),"| temperatura:",{r["temperatura"] for r in x},"| max_tokens:",dict(c.Counter(r.get("max_tokens") for r in x)))
    print("   tokens/chamada (mediana):",sorted((r["uso_tokens"] or {}).get("total_tokens",0) for r in r1)[len(r1)//2])
    for k in falt[:10]: print("   falta:",k)
    if len(falt)>10: print("   ... e mais",len(falt)-10)
print("falhas registradas em falhas.jsonl:",nf)
