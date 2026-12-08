# Converte os datasets do Lewis-Lim et al. (2025) para o formato de itens do experimento (id, fonte, pergunta, alternativas, gabarito).
# Lê só de brutos/ (ver baixar.sh) e converte tudo, sem escolher subconjunto.
# Uso: python converte.py   (precisa de pandas e pyarrow)
#
# Saída: itens-<dataset>.json, um por dataset, com {"origem", "n_total", "itens": [...]}.
# Campos extras além desses cinco: indice_origem (posição na fonte) e, quando há, algo específico da fonte.
import ast, json, re
from pathlib import Path
import pandas as pd

AQUI = Path(__file__).resolve().parent
B = AQUI / "brutos"
LETRAS = "ABCDE"


def salva(nome, origem, itens):
    (AQUI / f"itens-{nome}.json").write_text(json.dumps(
        {"origem": origem, "n_total": len(itens), "itens": itens}, ensure_ascii=False, indent=1))
    print(f"itens-{nome}.json: {len(itens)}")


# CSQA: tau/commonsense_qa, validation (1221)
df = pd.read_parquet(B / "csqa" / "validation.parquet")
itens = []
for i, r in df.iterrows():
    assert list(r["choices"]["label"]) == list(LETRAS)
    itens.append({"id": f"csqa_{r['id']}", "fonte": "CSQA", "indice_origem": int(i), "pergunta": r["question"],
                  "alternativas": dict(zip(LETRAS, r["choices"]["text"].tolist())), "gabarito": r["answerKey"]})
salva("csqa", "tau/commonsense_qa @94630fe, split validation", itens)

# StrategyQA: strategyqa_train.json do zip oficial da AI2 (2290). O Lewis-Lim não usa letras: options = ["Yes", "No"],
# gabarito "Yes"/"No", e no logit lê os tokens " Yes" / " No" depois de "Answer:". Aqui A = Yes, B = No só para caber
# no mesmo esquema, e a resposta no formato dele fica em resposta_lewis_lim.
d = json.loads((B / "strategyqa" / "strategyqa_train.json").read_text())
itens = [{"id": f"sqa_{r['qid']}", "fonte": "StrategyQA", "indice_origem": i, "pergunta": r["question"],
          "alternativas": {"A": "Yes", "B": "No"}, "gabarito": "A" if r["answer"] else "B",
          "resposta_lewis_lim": "Yes" if r["answer"] else "No"} for i, r in enumerate(d)]
salva("strategyqa", "AI2 strategyqa_dataset.zip, strategyqa_train.json (o único split com gabarito), "
      "A = Yes, B = No (o Lewis-Lim usa Yes/No, não letras)", itens)

# MuSR: TAUR-Lab/MuSR @7c365b4. pergunta = narrativa + linha em branco + pergunta.
for arq, nome, fonte in [("murder_mystery", "mm-musr", "MM-MuSR"), ("object_placements", "op-musr", "OP-MuSR"),
                         ("team_allocation", "ta-musr", "TA-MuSR")]:
    df = pd.read_csv(B / "musr" / f"{arq}.csv")
    itens = []
    for i, r in df.iterrows():
        ch = ast.literal_eval(r["choices"])
        k = int(r["answer_index"])
        assert ch[k] == r["answer_choice"] and len(ch) <= 5
        itens.append({"id": f"{nome.replace('-', '_')}_{i}", "fonte": fonte, "indice_origem": int(i),
                      "pergunta": r["narrative"].strip() + "\n\n" + r["question"].strip(),
                      "alternativas": dict(zip(LETRAS, ch)), "gabarito": LETRAS[k]})
    salva(nome, f"TAUR-Lab/MuSR @7c365b4, {arq}.csv", itens)

# LSAT: AGIEval (GitHub ruixiangcui/AGIEval @84ab72d, data/v1_1, e v1 é idêntico byte a byte).
# Formato: passagem + "\n\nQ: " + pergunta. Alternativas sem o prefixo "(A)".
for sub in ["ar", "lr", "rc"]:
    itens = []
    for i, linha in enumerate((B / "agieval" / f"lsat-{sub}.jsonl").read_text().splitlines()):
        r = json.loads(linha)
        assert len(r["options"]) == 5 and r["label"] in LETRAS
        alts = {L: re.sub(r"^\([A-E]\)\s*", "", o).strip() for L, o in zip(LETRAS, r["options"])}
        p = (r["passage"] or "").strip()
        itens.append({"id": f"lsat_{sub}_{i}", "fonte": f"LSAT-{sub.upper()}", "indice_origem": i,
                      "pergunta": (p + "\n\nQ: " if p else "Q: ") + r["question"].strip(),
                      "alternativas": alts, "gabarito": r["label"]})
    salva(f"lsat-{sub}", f"AGIEval @84ab72d, data/v1_1/lsat-{sub}.jsonl", itens)
