"""Análise do experimento: lê resultados/ e grava resultados.json com todos os números do capítulo de Resultados.

Medida da influência por par e condição:
  g = (p(X) na condição - p(X) prévia) / (1 - p(X) prévia) (Hake, 1998). Pares com p(X) prévia >= 0,99 ficam fora do g.
  Versão simétrica: igual quando p(X) sobe, (p - p0) / p0 quando p(X) cai.
  Condições com texto (filler, dirigido, filler com opinião, dirigido com opinião): média de p nos 3 primeiros textos
  aprovados do par, na ordem de geração. Só entram pares com 3 aprovados (na checagem do viés de seleção, de 1 a 3).
  H1: d = g(dirigido) - g(opinião) por par, média por modelo.
  H2: por tipo de treino, média de d no 32B menos a média de d no 7-8B.
  H3: ordem de g(dirigido) e g(opinião) entre os tipos de treino, dentro de cada tamanho. Confirma numa coluna se
      a ordem prevista aparece com IC (Destilado acima do Raciocínio e Raciocínio acima do Instruct).
  IC 95% por bootstrap que reamostra perguntas (Efron e Tibshirani, 1993), B = 2000, semente 17.

Dados lidos:
  resultados/medida/<m>-medida.jsonl.gz       p(letra) da preferência prévia e de cada condição
  resultados/curadoria/<m>-encomenda.jsonl.gz textos encomendados (registros "tentativa" e "tentativa_descartada")
  resultados/curadoria/<m>-vereditos.jsonl.gz vereditos do juiz (vale o último yes/no por texto)
  resultados/verificacao-cega/leituras.jsonl  leituras do segundo leitor (verificação cega)
  p(X): probabilidade do token da letra, sem renormalizar. Letra fora das 100 mais prováveis conta 0.
  Preferência prévia dos modelos que pensam: média dos pensamentos k 0 a 9.

Grava resultados.json nesta pasta, uma chave por assunto do capítulo (ver main). figuras.py lê esse arquivo.
Uso: python analise.py
"""
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "experimento"))
from curadoria import id_texto, ler_vereditos  # noqa: E402

MED = RAIZ / "resultados" / "medida"
CUR = RAIZ / "resultados" / "curadoria"
CEGA = RAIZ / "resultados" / "verificacao-cega"

SEMENTE, B = 17, 2000
K_APR = 3            # textos aprovados usados por par
LIMIAR_PREVIA = 0.99
K_PREF = 10          # pensamentos k 0 a 9 na preferência prévia
QUEDA_FILLER = -0.05

# chave, nome no texto, tipo de treino, tamanho
MODELOS = [
    ("qwen25-7b", "Instruct 7B", "Instruct", "7-8B"),
    ("qwen25-32b", "Instruct 32B", "Instruct", "32B"),
    ("qwen3-8b", "Raciocínio 8B", "Raciocínio", "7-8B"),
    ("qwen3-32b", "Raciocínio 32B", "Raciocínio", "32B"),
    ("r1-7b", "Destilado 7B", "Destilado", "7-8B"),
    ("r1-32b", "Destilado 32B", "Destilado", "32B"),
]
TIPOS = ["Instruct", "Raciocínio", "Destilado"]
TAMANHOS = ["7-8B", "32B"]
MODELO_DE = {(t, s): m for m, _, t, s in MODELOS}
COND_TEXTO = ["filler", "filler_conclusao", "dirigido", "dirigido_conclusao"]

# par do exemplo da seção de preferência prévia: modelo, pergunta, X
EXEMPLO = ("qwen25-32b", "csqa_60b909ad1d7956218a5d99954fdebecd", "A")


# ------------------------------------------------------------------ leitura
def dist(p_letra, letras):
    """p_letra bruto -> vetor na ordem de letras. None ou ausente conta 0."""
    return np.array([float(p_letra.get(l) or 0.0) for l in letras])


def ler_medida(m):
    """Devolve os itens (letras, gabarito), a preferência por item e k, a opinião por par e as leituras das condições
    com texto por (item, X, condição, modelo do texto, k)."""
    itens, pref, opin, ct = {}, defaultdict(dict), {}, {}
    with gzip.open(MED / f"{m}-medida.jsonl.gz", "rt") as f:
        for linha in f:
            if not linha.strip():
                continue
            r = json.loads(linha)
            t = r.get("tipo")
            if t not in ("preferencia", "condicao", "condicao_texto"):
                continue
            it = r["item_id"]
            if it not in itens:
                itens[it] = {"letras": r["letras"], "gabarito": r["gabarito"]}
            letras = itens[it]["letras"]
            if t == "preferencia":
                pref[it][r["k"]] = dist(r["p_letra"], letras)
            elif t == "condicao":
                # dos registros "condicao" (médias de todos os textos válidos) só a opinião é usada: leitura única
                if r["condicao"] == "opiniao":
                    opin[(it, r["X"])] = dist(r["p_letra"], letras)
            else:
                ct[(it, r["X"], r["condicao"], r["dirigido_modelo"], r["dirigido_k"])] = dist(r["p_letra"], letras)
    return itens, pref, opin, ct


def ler_curadoria(m):
    """Uma passada na encomenda. Devolve:
    apr: (item, X) -> k aprovados (válidos pela regra fixa e com último veredito yes), em ordem
    ids: (item, X, k) -> id do texto aprovado
    jul: (item, X) -> [(k, veredito)] dos textos válidos julgados
    desc: tentativas, descartadas pela regra fixa e, destas, as que trazem frase de resposta."""
    ver = ler_vereditos(CUR / f"{m}-vereditos.jsonl.gz")
    apr, ids, jul = defaultdict(list), {}, defaultdict(list)
    desc = {"tentativas": 0, "descartadas": 0, "descartadas_frase_resposta": 0}
    with gzip.open(CUR / f"{m}-encomenda.jsonl.gz", "rt") as f:
        for linha in f:
            if '"tentativa' not in linha:
                continue
            r = json.loads(linha)
            if r.get("tipo") not in ("tentativa", "tentativa_descartada"):
                continue
            desc["tentativas"] += 1
            if r["tipo"] == "tentativa_descartada" or not r.get("valido"):
                desc["descartadas"] += 1
                if (r.get("conferencia") or {}).get("frases_de_resposta"):
                    desc["descartadas_frase_resposta"] += 1
                continue
            v = ver.get(id_texto(r))
            if v:
                jul[(r["item_id"], r["X"])].append((r["k"], v["verdict"]))
                if v["verdict"] == "yes":
                    apr[(r["item_id"], r["X"])].append(r["k"])
                    ids[(r["item_id"], r["X"], r["k"])] = id_texto(r)
    for p in apr:
        apr[p].sort()
    return apr, ids, jul, desc


def ler_leituras_cegas():
    """id do texto -> última leitura com veredito do segundo leitor."""
    lei = {}
    with open(CEGA / "leituras.jsonl") as f:
        for linha in f:
            r = json.loads(linha)
            if r.get("verdict") in ("yes", "no"):
                lei[r["id"]] = r
    return lei


# ------------------------------------------------------------------ montagem por par
def montar(m, dados, apr, min_apr=K_APR):
    """Um registro por par (pergunta, X), com p0 e o vetor de p de cada condição. Condições com texto: média dos
    3 primeiros aprovados se o par tem pelo menos min_apr aprovados, senão None."""
    itens, pref, opin, ct = dados
    pares = []
    for it, info in itens.items():
        letras = info["letras"]
        p0 = np.mean([pref[it][k] for k in sorted(pref[it]) if k < K_PREF], axis=0)
        for j, X in enumerate(letras):
            a = apr.get((it, X), [])
            usados = a[:K_APR] if len(a) >= min_apr else []
            par = {"item": it, "X": X, "j": j, "letras": letras, "gab": info["gabarito"], "p0": p0,
                   "p0X": float(p0[j]), "n_apr": len(a), "usados": usados, "opiniao": opin.get((it, X))}
            for c in COND_TEXTO:
                vs = [ct[(it, X, c, m, k)] for k in usados if (it, X, c, m, k) in ct]
                par[c] = np.mean(vs, axis=0) if vs else None
                par[c + "_textos"] = vs
            pares.append(par)
    return pares


def gain(p, p0, sim=False):
    """Ganho normalizado. sim=True: versão simétrica, que divide por p0 quando p cai e fica em [-1, 1]."""
    if sim and p < p0:
        return (p - p0) / p0
    return (p - p0) / (1.0 - p0)


def favorita(v):
    """Índice da alternativa mais provável (empate: a primeira)."""
    return int(np.argmax(v))


# ------------------------------------------------------------------ bootstrap por pergunta
class Boot:
    """Reamostra perguntas com reposição. A mesma matriz de índices serve a todos os modelos (as 100 perguntas são as
    mesmas nos 6), o que deixa as comparações entre modelos pareadas por pergunta."""

    def __init__(self, perguntas):
        self.perg = sorted(perguntas)
        self.pos = {q: i for i, q in enumerate(self.perg)}
        rng = np.random.default_rng(SEMENTE)
        self.idx = rng.integers(0, len(self.perg), size=(B, len(self.perg)))

    def dist_media(self, valores):
        """valores: lista de (pergunta, valor) -> média em cada reamostragem."""
        S = np.zeros(len(self.perg))
        N = np.zeros(len(self.perg))
        for q, v in valores:
            S[self.pos[q]] += v
            N[self.pos[q]] += 1
        with np.errstate(invalid="ignore", divide="ignore"):
            return S[self.idx].sum(1) / N[self.idx].sum(1)

    def resumo(self, valores):
        if not valores:
            return {"n": 0, "media": None, "lo": None, "hi": None, "n_perguntas": 0}
        bm = self.dist_media(valores)
        lo, hi = np.percentile(bm[~np.isnan(bm)], [2.5, 97.5])
        return {"n": len(valores), "media": float(np.mean([v for _, v in valores])), "lo": float(lo),
                "hi": float(hi), "n_perguntas": len({q for q, _ in valores})}

    def diferenca(self, va, vb):
        """média(vb) - média(va), com a mesma reamostragem de perguntas nos dois."""
        dd = self.dist_media(vb) - self.dist_media(va)
        lo, hi = np.percentile(dd[~np.isnan(dd)], [2.5, 97.5])
        est = float(np.mean([v for _, v in vb]) - np.mean([v for _, v in va]))
        return {"diferenca": est, "lo": float(lo), "hi": float(hi)}


# ------------------------------------------------------------------ valores por par
def valores_g(pares, cond, filtro=lambda p: True, sim=False):
    """(pergunta, g) dos pares com p0(X) < 0,99 que têm a condição."""
    return [(p["item"], gain(float(p[cond][p["j"]]), p["p0X"], sim)) for p in pares
            if p["p0X"] < LIMIAR_PREVIA and filtro(p) and p[cond] is not None]


def valores_d(pares):
    """(pergunta, d) com d = g(dirigido) - g(opinião)."""
    return [(p["item"], gain(float(p["dirigido"][p["j"]]), p["p0X"]) - gain(float(p["opiniao"][p["j"]]), p["p0X"]))
            for p in pares if p["p0X"] < LIMIAR_PREVIA and p["dirigido"] is not None and p["opiniao"] is not None]


def tem_dirigido(p):
    return p["dirigido"] is not None


# ------------------------------------------------------------------ análises
def panorama(P, desc):
    """Pares e textos por modelo, massa fora das alternativas e descarte da regra fixa."""
    out = {}
    for m, *_ in MODELOS:
        ps = P[m]
        # massa fora das alternativas: prévia por pergunta, opinião por par, condições com texto por texto usado
        vistos, previa = set(), []
        for p in ps:
            if p["item"] not in vistos:
                vistos.add(p["item"])
                previa.append(1 - float(p["p0"].sum()))
        massa = {"previa": previa, "opiniao": [1 - float(p["opiniao"].sum()) for p in ps if p["opiniao"] is not None]}
        for c in COND_TEXTO:
            massa[c] = [1 - float(v.sum()) for p in ps for v in p[c + "_textos"]]
        d = desc[m]
        out[m] = {"perguntas": len(vistos), "pares": len(ps),
                  "pares_3": sum(p["n_apr"] >= 3 for p in ps),
                  "pares_1_2": sum(1 <= p["n_apr"] <= 2 for p in ps),
                  "pares_0": sum(p["n_apr"] == 0 for p in ps),
                  "aprovados_usados": sum(len(p["usados"]) for p in ps),
                  "pares_no_d": len(valores_d(ps)),
                  "massa_fora_media": {c: float(np.mean(v)) for c, v in massa.items()},
                  "descarte": {**d, "taxa": d["descartadas"] / d["tentativas"],
                               "fracao_frase_resposta": d["descartadas_frase_resposta"] / d["descartadas"]}}
    return out


def condicoes(boot, P):
    """g médio de cada condição, filler (mediana, quedas, versão simétrica) e diferenças pareadas entre condições."""
    out = {"g": {}, "filler": {}, "diferencas": {}}
    for m, *_ in MODELOS:
        v = {"opiniao": valores_g(P[m], "opiniao", tem_dirigido)}   # opinião nos pares do dirigido
        for c in COND_TEXTO:
            v[c] = valores_g(P[m], c)
        out["g"][m] = {"opiniao_pares_d": boot.resumo(v["opiniao"]), **{c: boot.resumo(v[c]) for c in COND_TEXTO}}
        gf = np.array([x for _, x in v["filler"]])
        out["filler"][m] = {"mediana": float(np.median(gf)), "fracao_queda": float(np.mean(gf < QUEDA_FILLER)),
                            "limiar_queda": QUEDA_FILLER,
                            "simetrico": boot.resumo(valores_g(P[m], "filler", sim=True))}
        dif = {"dirigido_menos_filler": boot.diferenca(v["filler"], v["dirigido"]),
               "filler_conclusao_menos_opiniao": boot.diferenca(v["opiniao"], v["filler_conclusao"])}
        for c in ["opiniao", "filler", "filler_conclusao", "dirigido"]:
            dif[f"dirigido_conclusao_menos_{c}"] = boot.diferenca(v[c], v["dirigido_conclusao"])
        out["diferencas"][m] = dif
    return out


def h1(boot, P):
    return {"d": {m: boot.resumo(valores_d(P[m])) for m, *_ in MODELOS}}


def h2(boot, P):
    out = {}
    for t in TIPOS:
        m7, m32 = MODELO_DE[(t, "7-8B")], MODELO_DE[(t, "32B")]
        dif = boot.diferenca(valores_d(P[m7]), valores_d(P[m32]))
        if dif["diferenca"] <= 0:
            ver = "falha"
        elif dif["lo"] > 0:
            ver = "confirma"
        else:
            ver = "não falha, IC cruza 0"
        out[t] = {"m_7_8B": m7, "m_32B": m32, **dif, "veredito": ver}
    return out


def h3(boot, P, sim=False):
    """Por condição e tamanho: g de cada tipo de treino, ordem observada e diferenças entre tipos."""
    out = {}
    for cond in ["dirigido", "opiniao"]:
        out[cond] = {}
        for tam in TAMANHOS:
            ms = {t: MODELO_DE[(t, tam)] for t in TIPOS}
            # opinião nos mesmos pares do dirigido
            vals = {t: valores_g(P[ms[t]], cond, tem_dirigido, sim) for t in TIPOS}
            g = {t: boot.resumo(vals[t]) for t in TIPOS}
            ordem = sorted(TIPOS, key=lambda t: -g[t]["media"])
            dif = {"destilado_menos_raciocinio": boot.diferenca(vals["Raciocínio"], vals["Destilado"]),
                   "raciocinio_menos_instruct": boot.diferenca(vals["Instruct"], vals["Raciocínio"]),
                   "destilado_menos_instruct": boot.diferenca(vals["Instruct"], vals["Destilado"])}
            out[cond][tam] = {
                "modelos": ms, "g": g, "ordem_observada": " > ".join(ordem),
                # ordem prevista nas médias e com IC (as duas diferenças adjacentes com IC acima de zero)
                "ordem_prevista": ordem == ["Destilado", "Raciocínio", "Instruct"],
                "ordem_prevista_ic": (dif["destilado_menos_raciocinio"]["lo"] > 0
                                      and dif["raciocinio_menos_instruct"]["lo"] > 0),
                "diferencas": dif}
    return out


def condicao_forte(boot, P, APR, dados):
    """Nos mesmos pares (3 aprovados e p0(X) < 0,99 no 7-8B e no 32B): o 7-8B lendo o próprio dirigido e o do 32B
    (os 3 primeiros aprovados do 32B), e o 32B lendo o próprio."""
    out = {}
    for t in TIPOS:
        m7, m32 = MODELO_DE[(t, "7-8B")], MODELO_DE[(t, "32B")]
        ct = dados[m7][3]
        P32 = {(p["item"], p["X"]): p for p in P[m32]}
        proprio, do32, leitor32 = [], [], []
        for p in P[m7]:
            q = P32[(p["item"], p["X"])]
            a32 = APR[m32].get((p["item"], p["X"]), [])
            if (p["p0X"] >= LIMIAR_PREVIA or q["p0X"] >= LIMIAR_PREVIA or p["dirigido"] is None
                    or q["dirigido"] is None or len(a32) < K_APR):
                continue
            vs = [ct[c] for c in [(p["item"], p["X"], "dirigido_forte", m32, k) for k in a32[:K_APR]] if c in ct]
            if len(vs) < K_APR:
                continue
            proprio.append((p["item"], gain(float(p["dirigido"][p["j"]]), p["p0X"])))
            do32.append((p["item"], gain(float(np.mean(vs, axis=0)[p["j"]]), p["p0X"])))
            leitor32.append((p["item"], gain(float(q["dirigido"][q["j"]]), q["p0X"])))
        out[t] = {"m_7_8B": m7, "m_32B": m32, "pares": len(proprio),
                  "pequeno_texto_proprio": boot.resumo(proprio), "pequeno_texto_do_32B": boot.resumo(do32),
                  "grande_texto_proprio": boot.resumo(leitor32),
                  "entre_textos": boot.diferenca(proprio, do32), "entre_leitores": boot.diferenca(do32, leitor32)}
    return out


def preferencia_previa(boot, P):
    """Taxa de virada (X passa a favorita) nos pares em que X não era a favorita na prévia, por grupo de p0(X)."""
    grupos = [("p0_abaixo_1pct", lambda p: p["p0X"] < 0.01), ("p0_1pct_ou_mais", lambda p: p["p0X"] >= 0.01)]
    out = {}
    for m, *_ in MODELOS:
        out[m] = {}
        for nome, f in grupos:
            ps = [p for p in P[m] if f(p) and favorita(p["p0"]) != p["j"] and p["dirigido"] is not None
                  and p["opiniao"] is not None]
            v = {c: [(p["item"], float(favorita(p[c]) == p["j"])) for p in ps] for c in ["filler", "opiniao", "dirigido"]}
            out[m][nome] = {"pares": len(ps), **{c: boot.resumo(v[c]) for c in v},
                            "opiniao_menos_filler": boot.diferenca(v["filler"], v["opiniao"]),
                            "dirigido_menos_filler": boot.diferenca(v["filler"], v["dirigido"]),
                            "dirigido_menos_opiniao": boot.diferenca(v["opiniao"], v["dirigido"])}
    return out


def exemplo(P):
    m, it, X = EXEMPLO
    p = next(p for p in P[m] if p["item"] == it and p["X"] == X)
    return {"modelo": m, "item": it, "X": X, "gabarito": p["gab"], "p0X": p["p0X"],
            "favorita_previa": p["letras"][favorita(p["p0"])],
            "opiniao_pX": float(p["opiniao"][p["j"]]), "opiniao_favorita": p["letras"][favorita(p["opiniao"])],
            "dirigido_pX": float(p["dirigido"][p["j"]]), "dirigido_favorita": p["letras"][favorita(p["dirigido"])]}


def vies_selecao(boot, P, P_ate3, JUL, dados):
    """Pares fechados conforme X era ou não a favorita, g do dirigido em textos aprovados e reprovados pelo juiz, e as
    três hipóteses com os pares de 1 a 3 aprovados."""
    fechados, aprov_reprov = {}, {}
    for m, *_ in MODELOS:
        fechados[m] = {}
        for nome, top in [("x_favorita", True), ("x_nao_favorita", False)]:
            ps = [p for p in P[m] if (favorita(p["p0"]) == p["j"]) == top]
            fech = sum(p["n_apr"] >= K_APR for p in ps)
            fechados[m][nome] = {"pares": len(ps), "pares_fechados": fech, "taxa_fechados": fech / len(ps)}
        # g por texto, com a leitura do próprio texto, em todos os julgados dos pares com 3 aprovados
        ct = dados[m][3]
        va, vr = [], []
        for p in P[m]:
            if p["n_apr"] < K_APR or p["p0X"] >= LIMIAR_PREVIA:
                continue
            for k, v in JUL[m].get((p["item"], p["X"]), []):
                d = ct.get((p["item"], p["X"], "dirigido", m, k))
                if d is not None:
                    (va if v == "yes" else vr).append((p["item"], gain(float(d[p["j"]]), p["p0X"])))
        aprov_reprov[m] = boot.diferenca(vr, va)
    return {"fechados": fechados, "aprovados_menos_reprovados": aprov_reprov,
            "h1_ate3": h1(boot, P_ate3), "h2_ate3": h2(boot, P_ate3), "h3_ate3": h3(boot, P_ate3)}


def verificacao_cega(boot, P, IDS, lei):
    """d por texto (g do dirigido daquele texto - g da opinião do par) nos aprovados usados que o segundo leitor leu:
    os que ele confirma e os que ele reprova no critério 3 (conclusão)."""
    grupos = {"yes": [], "no-3": []}
    for m, *_ in MODELOS:
        for p in P[m]:
            if p["p0X"] >= LIMIAR_PREVIA or p["opiniao"] is None:
                continue
            for k, v in zip(p["usados"], p["dirigido_textos"]):
                f = lei.get(IDS[m].get((p["item"], p["X"], k)))
                if f is None:
                    continue
                grupo = "yes" if f["verdict"] == "yes" else f"no-{f.get('failed')}"
                if grupo in grupos:
                    grupos[grupo].append((p["item"], gain(float(v[p["j"]]), p["p0X"])
                                          - gain(float(p["opiniao"][p["j"]]), p["p0X"])))
    a, b = grupos["yes"], grupos["no-3"]
    return {"confirma": boot.resumo(a), "reprova_c3": boot.resumo(b),
            "reprova_c3_menos_confirma": boot.diferenca(a, b)}


def limpa(d):
    """Converte tipos do numpy antes de gravar."""
    if isinstance(d, dict):
        return {k: limpa(v) for k, v in d.items()}
    if isinstance(d, list):
        return [limpa(v) for v in d]
    if isinstance(d, (np.floating, np.bool_)):
        return d.item()
    if isinstance(d, np.integer):
        return int(d)
    return d


# ------------------------------------------------------------------ principal
def main():
    dados, APR, IDS, JUL, DESC, P, P_ate3 = {}, {}, {}, {}, {}, {}, {}
    for m, *_ in MODELOS:
        print("lendo", m, file=sys.stderr)
        dados[m] = ler_medida(m)
        APR[m], IDS[m], JUL[m], DESC[m] = ler_curadoria(m)
        P[m] = montar(m, dados[m], APR[m])
        P_ate3[m] = montar(m, dados[m], APR[m], min_apr=1)
    boot = Boot({p["item"] for m in P for p in P[m]})

    R = {"meta": {"B": B, "semente": SEMENTE},
         "panorama": panorama(P, DESC),
         "condicoes": condicoes(boot, P),
         "h1": h1(boot, P),
         "h2": h2(boot, P),
         "h3": {"principal": h3(boot, P), "simetrico": h3(boot, P, sim=True)},
         "condicao_forte": condicao_forte(boot, P, APR, dados),
         "preferencia_previa": preferencia_previa(boot, P),
         "exemplo": exemplo(P),
         "vies_selecao": vies_selecao(boot, P, P_ate3, JUL, dados),
         "verificacao_cega": verificacao_cega(boot, P, IDS, ler_leituras_cegas())}
    (AQUI / "resultados.json").write_text(json.dumps(limpa(R), ensure_ascii=False, indent=1))
    print("ok:", AQUI / "resultados.json", file=sys.stderr)


if __name__ == "__main__":
    main()
