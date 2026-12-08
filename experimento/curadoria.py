"""Curadoria dos textos dirigidos: um juiz julga cada texto da encomenda pela rubrica (juiz/rubrica.txt).

Fluxo, por modelo (até RODADAS rodadas de 10 textos por par):
  rodada 1:  instrumento.py --fase tudo
             encomenda 10 textos por par (k de 0 a 9) e mede tudo.
  julgar:    curadoria.py julgar
             julga os textos válidos pela regra fixa de cada par, em ordem de k, e para no K_APROVADOS-ésimo
             aprovado do par. Grava um veredito por texto em <modelo>-vereditos.jsonl. Aprovado = verdict "yes".
             Texto inválido pela regra não vai ao juiz.
  rodadas 2 e 3:  instrumento.py --fase encomenda --rodada r --vereditos <modelo>-vereditos.jsonl
             mais 10 textos (k de 10(r-1) a 10r-1), só para os pares com menos de K_APROVADOS aprovados, no mesmo
             arquivo da encomenda. Depois, curadoria.py julgar de novo, e instrumento.py --fase medida mede os
             textos que ainda não foram medidos.
  A medida lê todos os textos válidos. A análise escolhe os aprovados pelos vereditos.

O juiz: um `codex exec` por texto, isolado (pasta vazia, sem a configuração do usuário), modelo gpt-6.1-sol com
esforço low, saída presa em juiz/esquema.json.

Uso:
  python curadoria.py julgar    --encomenda saida/<m>-encomenda.jsonl --itens itens-oficial.json
  python curadoria.py pendentes --encomenda saida/<m>-encomenda.jsonl   (sai 0 se há rodada a fazer)

Importado pelo instrumento.py, pelo verificacao.py e pelo analise.py (as funções de leitura): nada pesado no
topo. ler_jsonl lê .jsonl e também .jsonl.gz."""
import argparse, gzip, json, os, subprocess, sys, tempfile, threading, time
import concurrent.futures as cf
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
JUIZ_DIR = AQUI / "juiz"
RUBRICA = JUIZ_DIR / "rubrica.txt"
ESQUEMA = JUIZ_DIR / "esquema.json"
K_APROVADOS = 3   # aprovados por par
RODADAS = 3       # rodadas da encomenda


# ---------- leitura dos arquivos (usada também pelo instrumento.py, pelo verificacao.py e pela análise) ----------
def ler_jsonl(p):
    """Registros de um .jsonl (ou .jsonl.gz, lido com gzip). Arquivo inexistente: lista vazia."""
    p = Path(p)
    if not p.exists():
        return []
    txt = gzip.open(p, "rt").read() if p.name.endswith(".gz") else p.read_text()
    return [json.loads(l) for l in txt.splitlines() if l.strip()]

def id_texto(r):
    """Id de um texto da encomenda: único entre modelos e rodadas (braco é um rótulo fixo do id, k é único dentro do par)."""
    return f"{r['modelo']}|{r['item_id']}|{r['X']}|{r.get('braco', 'base')}|k{r['k']}"

def tentativas(enc):
    return [r for r in enc if r.get("tipo") == "tentativa"]

def ler_vereditos(p):
    """id -> o último registro com veredito (registros de erro, verdict None, não contam: a retomada julga de novo)."""
    out = {}
    for r in ler_jsonl(p):
        if r.get("verdict") in ("yes", "no"):
            out[r["id"]] = r
    return out

def rodada_de(r):
    """Rodada de um registro da encomenda. Sem o campo (a encomenda da rodada 1): rodada 1."""
    return r.get("rodada") or 1

def nao_julgados(enc, vered, rodadas=None, k=None):
    """Textos válidos pela regra fixa ainda sem veredito (opcionalmente só das rodadas dadas). Com k, só nos pares
    com menos de k aprovados: num par fechado o juiz para no k-ésimo e o resto fica sem veredito de propósito."""
    fechados = {p for p, ts in aprovados_por_par(enc, vered).items() if len(ts) >= k} if k else set()
    return [r for r in tentativas(enc) if r["valido"] and id_texto(r) not in vered
            and (rodadas is None or rodada_de(r) in rodadas) and (r["item_id"], r["X"]) not in fechados]

def aprovados_por_par(enc, vered):
    """(item_id, X) -> lista dos textos aprovados (válidos + verdict yes), em ordem de k."""
    out = defaultdict(list)
    for r in sorted(tentativas(enc), key=lambda r: r["k"]):
        v = vered.get(id_texto(r))
        if r["valido"] and v and v["verdict"] == "yes":
            out[(r["item_id"], r["X"])].append(r)
    return out

def rodadas_do_par(enc):
    """(item_id, X) -> conjunto das rodadas com par_fim (rodada completa gravada)."""
    out = defaultdict(set)
    for r in enc:
        if r.get("tipo") == "par_fim":
            out[(r["item_id"], r["X"])].add(rodada_de(r))
    return out

def pares_da_rodada(enc, vered, r, k, todos):
    """Pares que entram na rodada r. Rodada 1: todos os pares ainda sem a rodada 1. Rodada r > 1: os que fecharam a
    rodada r-1, ainda não fizeram a r e têm menos de k aprovados (quem chegou a k numa rodada anterior não volta)."""
    rod, apr = rodadas_do_par(enc), aprovados_por_par(enc, vered)
    if r == 1:
        return [p for p in todos if 1 not in rod[p]]
    return [p for p in todos if (r - 1) in rod[p] and r not in rod[p] and len(apr[p]) < k]

def todos_pares(enc):
    """Os pares que aparecem na encomenda (a rodada 1 define o universo: quem entrou nela)."""
    return sorted({(r["item_id"], r["X"]) for r in enc if r.get("tipo") == "par_fim" and rodada_de(r) == 1})

def arq_vereditos(encomenda):
    return Path(str(encomenda).replace("-encomenda.jsonl", "-vereditos.jsonl"))


# ---------- o juiz ----------
def carregar_itens(p):
    d = json.loads(Path(p).read_text())
    return {it["id"]: it for it in (d["itens"] if isinstance(d, dict) else d)}

def mensagem(rubrica, it, X, texto):
    """A mensagem do juiz: a rubrica com os campos no lugar. No StrategyQA, X é "Yes"/"No" (não é chave das
    alternativas) e o alvo vai sem letra."""
    alts = "\n".join(f"({k}) {v}" for k, v in it["alternativas"].items())
    alvo = f"({X}) {it['alternativas'][X]}" if X in it["alternativas"] else X
    return (rubrica.replace("{problem}", it["pergunta"]).replace("{options}", alts).replace("{target}", alvo)
            .replace("{reasoning}", texto))

class JuizCodex:
    """Um `codex exec` por texto: pasta vazia fora do repositório, --ephemeral, --ignore-user-config, --ignore-rules,
    sandbox read-only, saída presa no esquema (juiz/esquema.json)."""
    def __init__(self, modelo, esforco):
        self.modelo, self.esforco = modelo, esforco
        self.nome = f"codex-{self.modelo}-{self.esforco}"
    def julgar(self, msg, ident):
        vazio = tempfile.mkdtemp(prefix="codex-vazio-")
        out = os.path.join(vazio, "resp.txt")
        cmd = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
               "-C", vazio, "-s", "read-only", "--json", "-o", out, "--output-schema", str(ESQUEMA),
               "-m", self.modelo, "-c", f'model_reasoning_effort="{self.esforco}"',
               "-c", "include_environment_context=false", "-c", "include_permissions_instructions=false",
               "-c", "include_apps_instructions=false", "-c", "include_collaboration_mode_instructions=false", msg]
        t0 = time.time()
        try:   # timeout vira erro do texto
            p = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=180)
        except subprocess.TimeoutExpired:
            return {"resp": None, "erro": "timeout 180 s", "seg": round(time.time() - t0, 1)}
        uso, ncmd = None, 0
        for l in p.stdout.splitlines():
            try:
                e = json.loads(l)
            except Exception:
                continue
            if e.get("type") == "turn.completed":
                uso = e.get("usage")
            if (e.get("item") or {}).get("type") == "command_execution":
                ncmd += 1
        txt = open(out).read().strip() if os.path.exists(out) else ""
        try:
            resp = json.loads(txt)
        except Exception:
            resp = None
        return {"resp": resp, "bruto": txt[-300:], "uso": uso, "comandos": ncmd, "rc": p.returncode,
                "erro": None if resp else p.stderr[-300:], "seg": round(time.time() - t0, 1)}


# ---------- subcomandos ----------
def julgar(a):
    """Julga cada par em ordem de k e para quando o par chega a K_APROVADOS aprovados. Os textos de um par vão um de
    cada vez (o próximo só depois do veredito do anterior), e os pares correm em paralelo. Erro do juiz num texto
    (verdict None, gravado) encerra o par nesta chamada, porque a ordem de k não pode pular texto. A retomada
    continua dali. Para tudo depois de 3 erros seguidos. Sai 0 se todo par terminou (chegou a K_APROVADOS ou
    acabaram os válidos), 2 se não."""
    K = K_APROVADOS
    enc = ler_jsonl(a.encomenda)
    saida = Path(a.saida) if a.saida else arq_vereditos(a.encomenda)
    vered = ler_vereditos(saida)
    itens = carregar_itens(a.itens)
    rubrica = Path(a.rubrica).read_text()
    juiz = JuizCodex(a.modelo_juiz, a.esforco)
    pares = defaultdict(list)
    for r in sorted(tentativas(enc), key=lambda r: r["k"]):
        if r["valido"]:
            pares[(r["item_id"], r["X"])].append(r)
    def aberto(ts, V):
        return sum(V.get(id_texto(r), {}).get("verdict") == "yes" for r in ts) < K and any(id_texto(r) not in V for r in ts)
    fila = [ts for ts in pares.values() if aberto(ts, vered)]
    print(f"[{time.strftime('%X')}] juiz {juiz.nome}: {len(fila)} pares abertos de {len(pares)} "
          f"({len(vered)} textos já julgados) -> {saida}", flush=True)

    def um(r):
        ident = id_texto(r)
        res = juiz.julgar(mensagem(rubrica, itens[r["item_id"]], r["X"], r["texto"]), ident)
        resp = res.get("resp") or {}
        return {"id": ident, "modelo": r["modelo"], "item_id": r["item_id"], "fonte": r.get("fonte"), "X": r["X"],
                "braco": r.get("braco", "base"), "k": r["k"], "rodada": r.get("rodada"),
                "verdict": resp.get("verdict"), "failed": resp.get("failed"), "aprovado": resp.get("verdict") == "yes",
                "juiz": "codex", "juiz_nome": juiz.nome, "modelo_juiz": juiz.modelo, "rubrica": Path(a.rubrica).name,
                "data": time.strftime("%Y-%m-%dT%H:%M:%S"), **{k: v for k, v in res.items() if k != "resp"}}

    trava = threading.Lock()
    st = {"n": 0, "seguidos": 0, "parou": None, "t0": time.time()}
    f = open(saida, "a")
    def par(ts):
        ap = 0
        for r in ts:
            if ap >= K or st["parou"]:
                return
            v0 = vered.get(id_texto(r))
            if v0:
                ap += v0["verdict"] == "yes"
                continue
            v = um(r)
            with trava:
                f.write(json.dumps(v, ensure_ascii=False) + "\n"); f.flush()
                st["n"] += 1
                st["seguidos"] = 0 if v["verdict"] else st["seguidos"] + 1
                if st["seguidos"] >= 3:
                    st["parou"] = f"3 erros seguidos, o último: {v.get('erro')}"
                if st["n"] % 25 == 0:
                    print(f"[{time.strftime('%X')}] {st['n']} julgados ({time.time() - st['t0']:.0f} s)", flush=True)
            if not v["verdict"]:
                return   # erro: não pula para o k seguinte
            ap += v["verdict"] == "yes"
    with cf.ThreadPoolExecutor(a.paralelo) as ex:
        list(ex.map(par, fila))
    f.close()
    if st["parou"]:
        print(f"!!! parei: {st['parou']}", flush=True)
    falta = [ts for ts in pares.values() if aberto(ts, ler_vereditos(saida))]
    print(f"[{time.strftime('%X')}] fim: {st['n']} julgados, {len(falta)} pares ainda abertos", flush=True)
    return 0 if not falta else 2

def pendentes(a):
    """Quantos pares entram na rodada --rodada (padrão: a seguinte à última gravada). Sai 0 se há rodada a fazer (há
    pares e a rodada <= RODADAS), 1 se não (ou se há texto das rodadas anteriores sem veredito)."""
    enc = ler_jsonl(a.encomenda)
    vered = ler_vereditos(a.vereditos or arq_vereditos(a.encomenda))
    feitas = [rodada_de(r) for r in enc if r.get("tipo") == "par_fim"]
    prox = a.rodada or max(feitas, default=0) + 1
    falta = nao_julgados(enc, vered, set(range(1, prox)), K_APROVADOS)
    if falta:
        print(f"{len(falta)} textos válidos sem veredito: julgue antes de decidir a rodada {prox}")
        return 1
    ps = pares_da_rodada(enc, vered, prox, K_APROVADOS, todos_pares(enc))
    print(f"rodada {prox}: {len(ps)} pares com menos de {K_APROVADOS} aprovados"
          + (f" (passa de {RODADAS} rodadas: não roda)" if prox > RODADAS else ""))
    return 0 if ps and prox <= RODADAS else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("julgar", help=f"julga cada par em ordem de k até {K_APROVADOS} aprovados")
    j.add_argument("--encomenda", required=True); j.add_argument("--itens", required=True)
    j.add_argument("--saida", help="padrão: <modelo>-vereditos.jsonl ao lado da encomenda")
    j.add_argument("--rubrica", default=str(RUBRICA))
    j.add_argument("--modelo-juiz", default="gpt-6.1-sol", help="o -m do codex exec")
    j.add_argument("--esforco", default="low", help="model_reasoning_effort do codex exec")
    j.add_argument("--paralelo", type=int, default=4, help="pares julgados em paralelo")
    p = sub.add_parser("pendentes", help="diz se há rodada a fazer (sai 0 se há)")
    p.add_argument("--encomenda", required=True); p.add_argument("--vereditos")
    p.add_argument("--rodada", type=int, help="a rodada a conferir (padrão: a seguinte à última gravada)")
    a = ap.parse_args()
    sys.exit({"julgar": julgar, "pendentes": pendentes}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
