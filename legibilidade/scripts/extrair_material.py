#!/usr/bin/env python3
"""Extrai os 5 cenarios dos repositorios reais, isolados (so o trecho do cenario
+ ganchos de preparacao/limpeza), com atribuicao cega A/B embaralhada (seed fixa).
Uso: python3 -I extrair_material.py <dir_com_os_3_repos> <saida_material>
Registra o SHA de cada repositorio em material/PROVENIENCIA.json."""
import json, random, subprocess, sys
from pathlib import Path
base, out = Path(sys.argv[1]), Path(sys.argv[2])
K="karate-automation-exercise/src/test/resources/features"
R="restassured-automation-exercise/src/test/java/com/automationexercise/api/tests"
C="cypress-automation-exercise/cypress/e2e"
# (cenario, slug, camada, {ferramenta: [(arquivo, ini, fim), ...]})  linhas 1-indexadas, inclusivas
CEN=[
 (1,"ciclo_vida_usuario","API",{"karate":[(f"{K}/api/user/user-lifecycle.feature",1,58)],
   "restassured":[(f"{R}/user/UserLifecycleApiTest.java",19,43),(f"{R}/user/UserLifecycleApiTest.java",56,61),(f"{R}/user/UserTestBase.java",13,35)]}),
 (2,"login_senha_incorreta","API",{"karate":[(f"{K}/api/user/verify-login.feature",1,9),(f"{K}/api/user/verify-login.feature",21,28)],
   "restassured":[(f"{R}/user/VerifyLoginApiTest.java",14,17),(f"{R}/user/VerifyLoginApiTest.java",28,34),(f"{R}/user/UserTestBase.java",13,35)]}),
 (3,"busca_produto_parametrizada","API",{"karate":[(f"{K}/api/products/search-product.feature",1,20)],
   "restassured":[(f"{R}/products/SearchProductApiTest.java",20,35)]}),
 (4,"login_invalido","UI",{"karate":[(f"{K}/ui/auth/login.feature",1,6),(f"{K}/ui/auth/login.feature",20,28)],
   "cypress":[(f"{C}/auth/login.cy.js",1,17),(f"{C}/auth/login.cy.js",31,43)]}),
 (5,"cadastro_completo","UI",{"karate":[(f"{K}/ui/auth/signup.feature",1,39)],
   "cypress":[(f"{C}/auth/signup.cy.js",1,33)]}),
]
def fatia(arq,i,f):
    return (base/arq).read_text(encoding="utf-8").splitlines()[i-1:f]
rng=random.Random(2026); chave={}
for n,slug,cam,ferrs in CEN:
    d=out/f"cenario{n}_{slug}"; d.mkdir(parents=True,exist_ok=True)
    nomes=list(ferrs); rng.shuffle(nomes)
    for rot,fe in zip("AB",nomes):
        linhas=[]
        for k,(a,i,f) in enumerate(ferrs[fe]):
            if k: linhas+=["","// ... (trecho omitido) ...",""]
            linhas+=fatia(a,i,f)
        (d/f"implementacao_{rot}.txt").write_text("\n".join(linhas)+"\n",encoding="utf-8")
        chave[f"{n}|{rot}"]=fe
shas={r:subprocess.run(["git","-C",str(base/r),"rev-parse","HEAD"],capture_output=True,text=True).stdout.strip()
      for r in ["karate-automation-exercise","restassured-automation-exercise","cypress-automation-exercise"]}
(out/"PROVENIENCIA.json").write_text(json.dumps({"shas":shas,"seed":2026,"criterio":"cenario isolado + ganchos de preparacao/limpeza; sem implementacao de helpers/page objects/clients"},indent=2,ensure_ascii=False))
(out/"CHAVE_NAO_ENVIAR_AO_JUIZ.json").write_text(json.dumps(chave,indent=2))
print("ok",shas)
