# Sorteia as 100 perguntas do experimento (itens-oficial.json): 20 por grupo, semente 17,
# sem as perguntas de excluidas.json (usadas nos testes preliminares), intercaladas por grupo.
import json, random
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DADOS = AQUI.parent / "dados"
SEMENTE = 17
GRUPOS = [("CSQA", ["itens-csqa.json"]), ("StrategyQA", ["itens-strategyqa.json"]),
          ("LSAT", ["itens-lsat-lr.json", "itens-lsat-ar.json", "itens-lsat-rc.json"]), ("MM-MuSR", ["itens-mm-musr.json"]),
          ("OP/TA-MuSR", ["itens-op-musr.json", "itens-ta-musr.json"])]
CAMPOS = ("id", "fonte", "pergunta", "alternativas", "gabarito", "resposta_lewis_lim")

excluidas = set(json.loads((AQUI / "excluidas.json").read_text()))
r = random.Random(SEMENTE)
por = []
for nome, arqs in GRUPOS:
    todos = [it for a in arqs for it in json.loads((DADOS / a).read_text())["itens"] if it["id"] not in excluidas]
    por.append([{k: it[k] for k in CAMPOS if k in it} | {"grupo": nome} for it in r.sample(todos, 20)])
itens = [por[g][k] for k in range(20) for g in range(len(GRUPOS))]
(AQUI / "itens-oficial.json").write_text(json.dumps({"itens": itens}, ensure_ascii=False, indent=1))
print(len(itens), "perguntas")
