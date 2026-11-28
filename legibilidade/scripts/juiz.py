#!/usr/bin/env python3
"""Executa o LLM como juiz e registra TUDO que o artigo precisa (rastreabilidade).
Uso:
  python3 -I scripts/juiz.py --modelo gemini_flash [--cenarios 1 2] [--perfis junior senior negocio] [--dry-run]
Cada chamada vira uma linha em resultados/chamadas.jsonl (retomavel: chamadas ja registradas sao puladas).
Chaves de API vem de variaveis de ambiente (nunca do arquivo)."""
import argparse, hashlib, json, os, random, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def ler(p): return Path(p).read_text(encoding="utf-8")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
cfg = json.loads(ler(R/"config/modelos.json")); P = cfg["parametros"]
perfis = json.loads(ler(R/"prompts/perfis.json")); obj = json.loads(ler(R/"config/objetivos.json"))
gab = json.loads(ler(R/"gabaritos/gabaritos.json")); sistema = ler(R/"prompts/sistema.txt")
rubrica = ler(R/"prompts/rubrica.txt"); t_abs = ler(R/"prompts/tarefa_absoluta.txt"); t_par = ler(R/"prompts/tarefa_pareada.txt")
def codigo(c, rot):
    d = next((R/"material").glob(f"cenario{c}_*")); return ler(d/f"implementacao_{rot}.txt")
def itens(c):
    # mistura verdadeiros e distratores com ordem fixa por cenario (semente), registrando o gabarito
    todos = [(t, True) for t in gab[str(c)]["verdadeiro"]] + [(t, False) for t in gab[str(c)]["falso"]]
    random.Random(P["semente"]*100+int(c)).shuffle(todos)
    return [{"id": i+1, "texto": t, "esperado": v} for i, (t, v) in enumerate(todos)]
def chamar(m, mensagens, dry):
    if dry:
        return {"model": "DRY-RUN", "texto": '{"dry_run":true}', "uso": {}, "http": 0}
    chave = os.environ.get(m["chave_env"]);
    if not chave: raise SystemExit(f"defina {m['chave_env']}")
    corpo = {"model": m["id"], "messages": mensagens, "temperature": P["temperatura"], "max_tokens": m.get("max_tokens", P["max_tokens"])}
    if m.get("enviar_semente", True): corpo["seed"] = P["semente"]
    req = urllib.request.Request(m["base_url"]+"/chat/completions", json.dumps(corpo).encode(),
          {"Content-Type": "application/json", "Authorization": "Bearer "+chave, "User-Agent": "Mozilla/5.0 (tcc-juiz)", "Accept": "application/json"})
    for tent in range(4):
        try:
            with urllib.request.urlopen(req, timeout=m.get("timeout_s", 300)) as r:
                j = json.loads(r.read()); return {"model": j.get("model"), "texto": j["choices"][0]["message"]["content"], "uso": j.get("usage", {}), "http": r.status}
        except urllib.error.HTTPError as e:
            corpo_e = e.read().decode(errors="replace")[:600]; ra = e.headers.get("retry-after")
            try: ra_s = float(ra) if ra else None
            except ValueError: ra_s = None
            baixo = corpo_e.lower()
            if e.code == 429 and ("per day" in baixo or "tpd" in baixo or "rpd" in baixo or (ra_s and ra_s > 300)):
                return {"model": None, "texto": "", "uso": {}, "http": 429, "erro": corpo_e, "limite_diario": True, "retry_after": ra_s}
            if e.code in (429, 500, 502, 503, 504) and tent < 3:
                time.sleep(min(ra_s, 120)+1 if ra_s else 20*(tent+1)); continue
            return {"model": None, "texto": "", "uso": {}, "http": e.code, "erro": corpo_e}
        except (TimeoutError, OSError) as e:   # timeout, conexao caiu, DNS etc.
            if tent < 3: time.sleep(10*(tent+1)); continue
            return {"model": None, "texto": "", "uso": {}, "http": -1, "erro": "rede/timeout: "+repr(e)[:300]}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--modelo", required=True)
    ap.add_argument("--cenarios", nargs="*", default=["1","2","3","4","5"]); ap.add_argument("--perfis", nargs="*", default=list(perfis))
    ap.add_argument("--repeticoes", type=int, default=None, help="limita repeticoes (ex.: 1 para um teste curto)"); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    m = next(x for x in cfg["modelos"] if x["rotulo"] == a.modelo)
    log = R/"resultados/chamadas.jsonl"; feitos = set()
    if log.exists():
        for l in log.read_text(encoding="utf-8").splitlines():
            d = json.loads(l)
            if d.get("http") == 200 and d.get("json_valido"): feitos.add(d["chave"])
    falhas = R/"resultados/falhas.jsonl"; seguidas = 0
    for rep in range(1, (a.repeticoes or P["repeticoes"])+1):
      for c in a.cenarios:
        for pf in a.perfis:
          tarefas = []
          for rot in "AB":
              its = itens(c); lista = "\n".join(f'{i["id"]}. {i["texto"]}' for i in its)
              tarefas.append(("abs", rot, rot, t_abs.format(perfil=perfis[pf], objetivo=obj[c], rotulo=rot, codigo=codigo(c, rot), rubrica=rubrica, itens=lista)))
          for ordem in (("A","B"), ("B","A")):
              tarefas.append(("par", "".join(ordem), "".join(ordem), t_par.format(perfil=perfis[pf], objetivo=obj[c], primeira=ordem[0], segunda=ordem[1], codigo1=codigo(c, ordem[0]), codigo2=codigo(c, ordem[1]))))
          for tipo, id_t, ordem, prompt in tarefas:
              chave = f"{a.modelo}|{rep}|{c}|{pf}|{tipo}|{id_t}"
              if chave in feitos: continue
              if m.get("mesclar_sistema"): msgs = [{"role": "user", "content": sistema + "\n\n" + prompt}]
              else: msgs = [{"role": "system", "content": sistema}, {"role": "user", "content": prompt}]
              print(f"[{datetime.now().strftime('%H:%M:%S')}] {chave} ... enviando", flush=True)
              t0 = time.time(); r = chamar(m, msgs, a.dry_run)
              print(f"    -> http {r['http']} em {time.time()-t0:.0f}s", flush=True)
              if r["http"] not in (0, 200):
                  with open(falhas, "a", encoding="utf-8") as f: f.write(json.dumps({"chave": chave, "quando_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "http": r["http"], "erro": r.get("erro")}, ensure_ascii=False)+"\n")
                  seguidas += 1
                  if r.get("limite_diario"): raise SystemExit("LIMITE DIARIO atingido. Nada foi perdido: rode o mesmo comando depois que o limite renovar (veja o painel). Detalhe: "+str(r.get("erro"))[:200])
                  if seguidas >= 3: raise SystemExit("3 falhas seguidas (ver resultados/falhas.jsonl). Pare, espere e rode de novo mais tarde.")
                  continue
              seguidas = 0
              try: ok = isinstance(json.loads(r["texto"].strip().strip("`").removeprefix("json").strip()), dict)
              except Exception: ok = False
              reg = {"chave": chave, "quando_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rotulo": a.modelo, "familia": m["familia"],
                     "modelo_pedido": m["id"], "modelo_retornado": r["model"], "temperatura": P["temperatura"], "max_tokens": m.get("max_tokens", P["max_tokens"]), "semente": P["semente"] if m.get("enviar_semente", True) else None, "repeticao": rep,
                     "cenario": c, "perfil": pf, "tipo": tipo, "ordem": ordem, "prompt_sha256": sha(prompt), "sistema_sha256": sha(sistema),
                     "itens_esperados": {str(i["id"]): i["esperado"] for i in itens(c)} if tipo == "abs" else None,
                     "json_valido": ok, "latencia_s": round(time.time()-t0, 2), "uso_tokens": r["uso"], "http": r["http"], "erro": r.get("erro"), "resposta_bruta": r["texto"]}
              with open(log, "a", encoding="utf-8") as f: f.write(json.dumps(reg, ensure_ascii=False)+"\n")
              if not a.dry_run:
                  tpm = m.get("tokens_por_minuto"); tok = (r["uso"] or {}).get("total_tokens") or 3000
                  time.sleep(max(2.5, tok/tpm*60) if tpm else 2.5)
    print("concluido; log em", log)
main()
