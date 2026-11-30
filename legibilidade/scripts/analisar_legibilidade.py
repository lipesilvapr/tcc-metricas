#!/usr/bin/env python3
"""Analise da legibilidade: juizes LLM (repeticao 1) x avaliacao humana. Somente biblioteca padrao.
Uso: python -I scripts/analisar_legibilidade.py   -> escreve analise/*.csv e analise/RESUMO.md"""
import csv, json, math, statistics as st, collections as c
from pathlib import Path
R = Path(__file__).resolve().parent.parent
FINAIS = ["gpt_oss_120b", "qwen", "nvidia_minimax"]          # juizes da analise principal
CRIT = ["clareza_intencao", "ruido_tecnico", "rastreabilidade_verificacoes", "esforco_leitura"]
PERFIS = ["junior", "senior", "negocio"]
chave = json.loads((R/"material/CHAVE_NAO_ENVIAR_AO_JUIZ.json").read_text())      # "n|A" -> ferramenta
OUT = R/"analise"; OUT.mkdir(exist_ok=True)

def parse(txt):
    t = (txt or "").strip()
    i, j = t.find("{"), t.rfind("}")
    try: return json.loads(t[i:j+1])
    except Exception: return None
def ranks(v):
    o = sorted(range(len(v)), key=lambda k: v[k]); r = [0.0]*len(v); i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and v[o[j+1]] == v[o[i]]: j += 1
        for k in range(i, j+1): r[o[k]] = (i+j)/2+1
        i = j+1
    return r
def pearson(a, b):
    ma, mb = st.mean(a), st.mean(b); sa = math.sqrt(sum((x-ma)**2 for x in a)); sb = math.sqrt(sum((y-mb)**2 for y in b))
    return float("nan") if sa == 0 or sb == 0 else sum((x-ma)*(y-mb) for x, y in zip(a, b))/(sa*sb)
def spearman(a, b): return pearson(ranks(a), ranks(b))
def alfa_ordinal(unidades):
    """Krippendorff alpha, metrica ordinal. unidades: lista de listas de notas (>=2 por unidade)."""
    vals = sorted({x for u in unidades for x in u}); idx = {v: i for i, v in enumerate(vals)}; k = len(vals)
    o = [[0.0]*k for _ in range(k)]
    for u in unidades:
        m = len(u)
        if m < 2: continue
        for a in range(m):
            for b in range(m):
                if a != b: o[idx[u[a]]][idx[u[b]]] += 1.0/(m-1)
    n_c = [sum(r) for r in o]; n = sum(n_c)
    def d2(ci, ki):
        lo, hi = min(ci, ki), max(ci, ki); s = sum(n_c[g] for g in range(lo, hi+1)) - (n_c[ci]+n_c[ki])/2
        return s*s
    do = sum(o[a][b]*d2(a, b) for a in range(k) for b in range(k) if a != b)
    de = sum(n_c[a]*n_c[b]*d2(a, b) for a in range(k) for b in range(k) if a != b)/(n-1)
    return 1 - do/de if de else float("nan")
def csvw(nome, cab, linhas):
    with open(OUT/nome, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(cab); w.writerows(linhas)

# ---------- carga ----------
log = [json.loads(l) for l in (R/"resultados/chamadas.jsonl").read_text(encoding="utf-8").splitlines()]
log = [x for x in log if x["rotulo"] in FINAIS and x["repeticao"] == 1 and x["http"] == 200 and x["json_valido"]]
nota = {}      # (modelo, cen, perfil, impl, crit) -> int
itens = []     # (modelo, cen, perfil, impl, id, esperado, resposta)
par = {}       # (modelo, cen, perfil, ordem) -> 'A'/'B'/'empate'
for x in log:
    j = parse(x["resposta_bruta"]); n, pf = x["cenario"], x["perfil"]
    if j is None: continue
    if x["tipo"] == "abs":
        for cr in CRIT:
            try: nota[(x["rotulo"], n, pf, x["ordem"], cr)] = int(j["criterios"][cr]["nota"])
            except Exception: pass
        for it in j.get("itens", []):
            r = str(it.get("resposta", "")).lower().replace("ã", "a")
            esp = x["itens_esperados"].get(str(it.get("id")))
            if esp is not None: itens.append((x["rotulo"], n, pf, x["ordem"], it["id"], esp, {"sim": True, "nao": False}.get(r)))
    else:
        p = str(j.get("preferida", "")).strip()
        par[(x["rotulo"], n, pf, x["ordem"])] = "empate" if p.lower() == "empate" else (p if p in ("A", "B") else None)
for r in csv.DictReader(open(R/"avaliacao_humana/notas_por_implementacao_PREENCHIDO.csv", encoding="utf-8-sig")):
    for cr in CRIT: nota[("humano", r["cenario"], r["perfil"], r["implementacao"], cr)] = int(r[cr])
hum_par = {}
for r in csv.DictReader(open(R/"avaliacao_humana/preferencia_pareada_PREENCHIDO.csv", encoding="utf-8-sig")):
    p = r["preferida(A/B/empate)"].strip(); hum_par[(r["cenario"], r["perfil"])] = "empate" if p.lower() == "empate" else p
MOD = FINAIS + ["humano"]; CEN = "12345"
ferr = lambda n, i: chave[f"{n}|{i}"]
tam = {}
for n in CEN:
    for i in "AB": tam[(n, i)] = len((next((R/"material").glob(f"cenario{n}_*"))/f"implementacao_{i}.txt").read_text(encoding="utf-8"))
L = []   # linhas do resumo
def P(s=""): L.append(s)

# ---------- 0. cobertura ----------
P("# Resumo da analise de legibilidade (repeticao 1, juizes finais)\n")
P(f"Juizes: {', '.join(FINAIS)} + avaliacao humana (autor). Notas validas: " + ", ".join(f"{m}={sum(1 for k in nota if k[0]==m)}/120" for m in MOD) + ".\n")

# ---------- 1. medias por ferramenta / perfil / modelo ----------
cab = ["modelo", "perfil", "ferramenta", "n_avaliacoes", "media_4_criterios"] + CRIT
linhas = []
for m in MOD:
    for pf in PERFIS + ["todos"]:
        for f in ["karate", "restassured", "cypress"]:
            vs = {cr: [nota[(m, n, p, i, cr)] for n in CEN for i in "AB" for p in PERFIS if (pf == "todos" or p == pf) and ferr(n, i) == f and (m, n, p, i, cr) in nota] for cr in CRIT}
            todos = [v for cr in CRIT for v in vs[cr]]
            if todos: linhas.append([m, pf, f, len(vs[CRIT[0]]), round(st.mean(todos), 2)] + [round(st.mean(vs[cr]), 2) for cr in CRIT])
csvw("medias_por_ferramenta.csv", cab, linhas)

# ---------- 2. diferenca pareada Karate - outra, por cenario ----------
P("## Diferenca de nota (Karate menos a outra ferramenta), media dos 4 criterios, por cenario e perfil\n")
dif_linhas = []; sinais = c.defaultdict(lambda: [0, 0, 0])
for m in MOD:
    for n in CEN:
        for pf in PERFIS:
            mk = {ferr(n, i): st.mean(nota[(m, n, pf, i, cr)] for cr in CRIT) for i in "AB" if all((m, n, pf, i, cr) in nota for cr in CRIT)}
            if len(mk) == 2:
                outra = [f for f in mk if f != "karate"][0]; d = mk["karate"]-mk[outra]
                dif_linhas.append([m, n, pf, outra, round(mk["karate"], 2), round(mk[outra], 2), round(d, 2)])
                sinais[(m, pf)][0 if d > 0 else (2 if d < 0 else 1)] += 1
csvw("diferenca_karate_menos_outra.csv", ["modelo", "cenario", "perfil", "outra", "karate", "outra_nota", "dif"], dif_linhas)
P("| modelo | perfil | Karate maior | empate | Karate menor |\n|---|---|---|---|---|")
for (m, pf), (a, e, b) in sorted(sinais.items(), key=lambda t: (MOD.index(t[0][0]), PERFIS.index(t[0][1]))): P(f"| {m} | {pf} | {a} | {e} | {b} |")
P("\n(5 cenarios por celula; descritivo, sem teste de hipotese.)\n")

# ---------- 3. concordancia entre juizes ----------
P("## Concordancia\n")
unid = [(n, pf, i, cr) for n in CEN for pf in PERFIS for i in "AB" for cr in CRIT]
def alfa(mods): return alfa_ordinal([[nota[(m, *u)] for m in mods] for u in unid if all((m, *u) in nota for m in mods)])
P(f"- Krippendorff alfa (ordinal), 3 modelos: **{alfa(FINAIS):.2f}**")
P(f"- Krippendorff alfa (ordinal), 3 modelos + humano: **{alfa(MOD):.2f}**")
for m in FINAIS: P(f"- alfa humano x {m}: {alfa(['humano', m]):.2f}")
P("\n| par | Spearman (120 notas) | diferenca absoluta media | mesma nota | diferenca <= 1 |\n|---|---|---|---|---|")
pares = [("humano", m) for m in FINAIS] + [(a, b) for k, a in enumerate(FINAIS) for b in FINAIS[k+1:]]
conc_l = []
for a, b in pares:
    us = [u for u in unid if (a, *u) in nota and (b, *u) in nota]; x = [nota[(a, *u)] for u in us]; y = [nota[(b, *u)] for u in us]
    row = [f"{a} x {b}", round(spearman(x, y), 2), round(st.mean(abs(p-q) for p, q in zip(x, y)), 2), round(sum(p == q for p, q in zip(x, y))/len(x), 2), round(sum(abs(p-q) <= 1 for p, q in zip(x, y))/len(x), 2)]
    conc_l.append(row); P("| " + " | ".join(map(str, row)) + " |")
csvw("concordancia_notas.csv", ["par", "spearman", "dif_abs_media", "mesma_nota", "dif_ate_1"], conc_l)
P("\nSpearman do humano por criterio e por perfil (media dos 3 modelos como referencia):\n")
P("| recorte | Spearman |\n|---|---|")
for cr in CRIT:
    us = [u for u in unid if u[3] == cr]; P(f"| criterio {cr} | {spearman([nota[('humano',*u)] for u in us], [st.mean(nota[(m,*u)] for m in FINAIS) for u in us]):.2f} |")
for pf in PERFIS:
    us = [u for u in unid if u[1] == pf]; P(f"| perfil {pf} | {spearman([nota[('humano',*u)] for u in us], [st.mean(nota[(m,*u)] for m in FINAIS) for u in us]):.2f} |")

# ---------- 4. comparacao pareada ----------
P("\n## Preferencia pareada\n")
P("| juiz | consistente nas 2 ordens | prefere Karate | outra | empate/indef. | concorda com o humano (15) |\n|---|---|---|---|---|---|")
pref_l = []
def tool_pref(n, p, ordem=None):          # traduz 'A'/'B' em ferramenta
    return "empate" if p == "empate" else (ferr(n, p) if p in ("A", "B") else None)
for m in FINAIS + ["humano"]:
    cons = tot = k_ = o_ = e_ = conc = 0
    for n in CEN:
        for pf in PERFIS:
            if m == "humano": ps = [hum_par.get((n, pf))]
            else: ps = [par.get((m, n, pf, "AB")), par.get((m, n, pf, "BA"))]
            ts = [tool_pref(n, p) for p in ps]
            if m != "humano":
                tot += 1; cons += (ts[0] == ts[1] and ts[0] is not None)
                final = ts[0] if ts[0] == ts[1] else "empate"       # inconsistente conta como empate
            else: final = ts[0]
            k_ += final == "karate"; o_ += final not in ("karate", "empate", None); e_ += final in ("empate", None)
            h = tool_pref(n, hum_par.get((n, pf)))
            if m != "humano": conc += (final == h)
            pref_l.append([m, n, pf, final])
    row = [m, f"{cons}/{tot}" if m != "humano" else "-", k_, o_, e_, f"{conc}/15" if m != "humano" else "-"]
    P("| " + " | ".join(map(str, row)) + " |")
csvw("preferencia_pareada_final.csv", ["juiz", "cenario", "perfil", "preferida"], pref_l)
P("\n(Resposta inconsistente entre as duas ordens conta como empate. Vies de posicao: ver contagem abaixo.)")
for m in FINAIS:
    pos = c.Counter(par.get((m, n, pf, o)) for n in CEN for pf in PERFIS for o in ("AB", "BA"))
    prim = sum(1 for n in CEN for pf in PERFIS for o in ("AB","BA") if par.get((m,n,pf,o)) == o[0]); seg = sum(1 for n in CEN for pf in PERFIS for o in ("AB","BA") if par.get((m,n,pf,o)) == o[1])
    P(f"- {m}: escolheu a 1a apresentada {prim}x e a 2a {seg}x (de 30).")

# ---------- 5. compreensao (gabarito) ----------
P("\n## Compreensao (itens do gabarito)\n")
P("| juiz | ferramenta | acerto | erro | nao_da_para_saber |\n|---|---|---|---|---|")
comp_l = []
for m in FINAIS:
    for f in ["karate", "restassured", "cypress"]:
        its = [t for t in itens if t[0] == m and ferr(t[1], t[3]) == f]
        if not its: continue
        ac = sum(t[6] == t[5] for t in its); nd = sum(t[6] is None for t in its); er = len(its)-ac-nd
        comp_l.append([m, f, len(its), ac, er, nd]); P(f"| {m} | {f} | {ac}/{len(its)} ({ac/len(its):.0%}) | {er} | {nd} |")
csvw("compreensao.csv", ["juiz", "ferramenta", "itens", "acertos", "erros", "nao_da_para_saber"], comp_l)
P("\nErros por item (itens que mais de um juiz errou):\n")
err = c.Counter((t[1], t[3], t[4], t[5]) for t in itens if t[6] != t[5])
for (n, i, idd, esp), q in err.most_common(8): P(f"- cenario {n}, impl. {i} ({ferr(n,i)}), item {idd} (esperado {'sim' if esp else 'nao'}): {q} erro(s)")

# ---------- 6. verbosidade ----------
P("\n## Verbosidade (tamanho do codigo x nota media)\n")
for m in MOD:
    xs, ys = [], []
    for n in CEN:
        for i in "AB":
            vs = [nota[(m, n, pf, i, cr)] for pf in PERFIS for cr in CRIT if (m, n, pf, i, cr) in nota]
            if vs: xs.append(tam[(n, i)]); ys.append(st.mean(vs))
    P(f"- {m}: Spearman(tamanho em caracteres, nota media) = {spearman(xs, ys):.2f} (10 implementacoes)")
P("\nTamanho em caracteres: " + "; ".join(f"c{n}{i}({ferr(n,i)})={tam[(n,i)]}" for n in CEN for i in "AB"))
# --- kappa ponderado quadratico: humano x mediana dos 3 modelos, por criterio (30 unidades cada)
def kappa_w(a, b, k=5):
    n = len(a); O = [[0]*k for _ in range(k)]
    for x, y in zip(a, b): O[x-1][y-1] += 1
    ra = [sum(O[i]) for i in range(k)]; cb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    w = lambda i, j: ((i-j)/(k-1))**2
    num = sum(w(i, j)*O[i][j]/n for i in range(k) for j in range(k)); den = sum(w(i, j)*ra[i]*cb[j]/n**2 for i in range(k) for j in range(k))
    return 1 - num/den if den else float("nan")
P("\nKappa ponderado (quadratico) do humano contra a mediana dos 3 modelos, por criterio:\n")
P("| criterio | kappa |\n|---|---|")
kap_l = []
for cr in CRIT:
    us = [u for u in unid if u[3] == cr]
    kv = kappa_w([nota[("humano", *u)] for u in us], [int(st.median(nota[(m, *u)] for m in FINAIS)) for u in us])
    P(f"| {cr} | {kv:.2f} |"); kap_l.append([cr, len(us), round(kv, 2)])
csvw("kappa_humano_mediana.csv", ["criterio", "unidades", "kappa_ponderado_quadratico"], kap_l)
_u120 = [(n, pf, i, cr) for n in CEN for pf in PERFIS for i in "AB" for cr in CRIT]
_u30 = [(n, pf, i) for n in CEN for pf in PERFIS for i in "AB"]
P(f"\nSpearman do humano contra a media dos 3 modelos: {spearman([nota[('humano', *u)] for u in _u120], [st.mean(nota[(m, *u)] for m in FINAIS) for u in _u120]):.2f} (120 notas); {spearman([st.mean(nota[('humano', *u, cr)] for cr in CRIT) for u in _u30], [st.mean(nota[(m, *u, cr)] for m in FINAIS for cr in CRIT) for u in _u30]):.2f} (30 unidades)")
(OUT/"RESUMO.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
