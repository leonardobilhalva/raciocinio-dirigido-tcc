"""Leitura cega dos vereditos do juiz pelo verificador.

O verificador é o Claude Fable 5.1, chamado por `claude -p` sem ferramentas, sem configuração e sem sessão, com esforço
baixo (--effort low, igual ao juiz). Ele recebe a mesma rubrica e a mesma mensagem que o juiz recebeu, em textos
aprovados e reprovados pelo juiz, nos seis modelos, sem ver o veredito do juiz.

Entradas (em resultados/verificacao-cega/, acompanham o repositório):
  amostra.json   ordem e lote de cada id
  chave.json     veredito do juiz por id
Os textos vêm de resultados/curadoria/<modelo>-encomenda.jsonl.gz, os itens de itens-oficial.json e a rubrica de
juiz/rubrica.txt.

Saídas (em resultados/verificacao-cega/):
  leituras.jsonl uma leitura por texto
  resultado.md   acordo entre juiz e leitor

Uso:
  python verificacao.py --lotes N      # lê os próximos N lotes incompletos (retoma pulando ids já lidos)
  python verificacao.py --resultado    # só recalcula resultado.md a partir de leituras.jsonl
"""
import argparse, hashlib, json, re, subprocess, tempfile, time
from collections import Counter
from datetime import datetime
from pathlib import Path

import curadoria as C                      # ler_jsonl, id_texto, tentativas, carregar_itens, mensagem

AQUI = Path(__file__).resolve().parent
CEGA = AQUI.parent / "resultados" / "verificacao-cega"
CUR = AQUI.parent / "resultados" / "curadoria"
ITENS = AQUI / "itens-oficial.json"
RUBRICA = AQUI / "juiz" / "rubrica.txt"
MODELOS = ["qwen25-7b", "qwen25-32b", "qwen3-8b", "qwen3-32b", "r1-7b", "r1-32b"]
MODELO = "claude-fable-5-1"
CMD = ["claude", "-p", "--model", MODELO, "--safe-mode", "--setting-sources", "",
       "--exclude-dynamic-system-prompt-sections", "--tools", "", "--strict-mcp-config",
       "--no-session-persistence", "--output-format", "json", "--effort", "low", "--system-prompt", ""]
ARQ = {k: CEGA / f for k, f in [("amostra", "amostra.json"), ("chave", "chave.json"),
                                 ("leituras", "leituras.jsonl"), ("resultado", "resultado.md")]}

agora = lambda: datetime.now().isoformat(timespec="seconds")


# ---------- chamada ao leitor ----------
def chamar_leitor(prompt, timeout=600):
    """Roda o claude numa pasta temporária vazia e devolve texto, envelope e erro."""
    t0 = time.time()
    try:
        with tempfile.TemporaryDirectory() as pasta:
            p = subprocess.run(CMD + [prompt], capture_output=True, text=True, cwd=pasta,
                               stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"erro": f"timeout {timeout} s", "seg": round(time.time() - t0, 1)}
    out = {"rc": p.returncode, "seg": round(time.time() - t0, 1), "stdout": p.stdout, "stderr": p.stderr[-2000:]}
    try:
        env = json.loads(p.stdout)
        out.update(texto=env.get("result"), envelope=env, is_error=env.get("is_error"),
                   modelos=list((env.get("modelUsage") or {}).keys()))
    except Exception:
        out["erro"] = "stdout não é JSON"
    if p.returncode != 0 and not out.get("erro"):
        out["erro"] = f"rc={p.returncode}"
    return out

def parse(txt):
    """Último objeto JSON com verdict yes ou no na resposta, ou None."""
    m = re.findall(r'\{[^{}]*"verdict"[^{}]*\}', txt or "")
    for s in reversed(m):
        try:
            d = json.loads(s)
        except Exception:
            continue
        if d.get("verdict") in ("yes", "no"):
            return d
    return None


# ---------- leitura ----------
def ler_lotes(n_lotes):
    am = json.loads(ARQ["amostra"].read_text())["amostra"]
    feitos = {json.loads(l)["id"] for l in ARQ["leituras"].read_text().splitlines() if l.strip()} \
        if ARQ["leituras"].exists() else set()
    pend_lotes = sorted({a["lote"] for a in am if a["id"] not in feitos})[:n_lotes]
    if not pend_lotes:
        print("nada pendente"); return
    itens = C.carregar_itens(ITENS)
    rubrica = RUBRICA.read_text()
    textos = {}
    for m in MODELOS:
        for r in C.tentativas(C.ler_jsonl(CUR / f"{m}-encomenda.jsonl.gz")):
            textos[C.id_texto(r)] = r
    for lote in pend_lotes:
        fila = [a for a in am if a["lote"] == lote and a["id"] not in feitos]
        for j, a in enumerate(fila, 1):
            r = textos[a["id"]]
            msg = C.mensagem(rubrica, itens[r["item_id"]], r["X"], r["texto"])   # a mesma mensagem do juiz
            for tent in range(3):
                res = chamar_leitor(msg)
                v = parse(res.get("texto"))
                if v or tent == 2:
                    break
                time.sleep(15)
            with open(ARQ["leituras"], "a") as f:
                f.write(json.dumps({
                    "id": a["id"], "lote": lote, "ordem": a["ordem"], "hora": agora(),
                    "verdict": (v or {}).get("verdict"), "failed": (v or {}).get("failed"),
                    "resposta": res.get("texto"), "seg": res.get("seg"), "tentativas": tent + 1,
                    "erro": None if v else (res.get("erro") or "sem JSON de veredito"),
                    "modelos": res.get("modelos"),
                    "prompt_sha": hashlib.sha256(msg.encode()).hexdigest()[:16]}, ensure_ascii=False) + "\n")
            print(f"lote {lote} {j}/{len(fila)} {a['id']}: {v} ({res.get('seg')} s)", flush=True)
    resultado()


# ---------- resultado ----------
def kappa(pares):
    n = len(pares)
    if not n or len({a for a, _ in pares}) < 2:   # juiz constante no recorte: kappa não se define
        return None
    po = sum(a == b for a, b in pares) / n
    ca, cb = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return None if pe == 1 else (po - pe) / (1 - pe)

def resultado():
    chave = json.loads(ARQ["chave"].read_text())
    lid = [json.loads(l) for l in ARQ["leituras"].read_text().splitlines() if l.strip()]
    ok = [x for x in lid if x["verdict"] in ("yes", "no")]
    lotes = sorted({x["lote"] for x in lid})
    f = lambda k: "n/d" if k is None else f"{k:.2f}".replace(".", ",")
    pct = lambda a, b: f"{a}/{b} ({100 * a / b:.0f}%)" if b else "0/0"
    cat = lambda v, fl: "yes" if v == "yes" else f"no-{fl}"
    L = [f"# Verificação cega: resultado (lotes {', '.join(map(str, lotes))})", "",
         f"Gerado por `verificacao.py --resultado`. **Textos com veredito do leitor: {len(ok)}** "
         f"({len(lid) - len(ok)} sem veredito do leitor).", "",
         "| recorte | n | acordo no veredito | kappa (yes/no) | acordo no critério (yes,1,2,3) | kappa (4 classes) |",
         "|---|---|---|---|---|---|"]
    def linha(nome, xs):
        pv = [(chave[x["id"]]["verdict_juiz"], x["verdict"]) for x in xs]
        pc = [(cat(chave[x["id"]]["verdict_juiz"], chave[x["id"]]["failed_juiz"]), cat(x["verdict"], x["failed"])) for x in xs]
        L.append(f"| {nome} | {len(xs)} | {pct(sum(a == b for a, b in pv), len(xs))} | {f(kappa(pv))} | "
                 f"{pct(sum(a == b for a, b in pc), len(xs))} | {f(kappa(pc))} |")
    linha("todos", ok)
    linha("aprovados pelo juiz", [x for x in ok if chave[x["id"]]["verdict_juiz"] == "yes"])
    linha("reprovados pelo juiz", [x for x in ok if chave[x["id"]]["verdict_juiz"] == "no"])
    for c in (1, 2, 3):
        linha(f"reprovados no critério {c}", [x for x in ok if chave[x["id"]]["failed_juiz"] == c])
    L += ["", "Kappa não se calcula onde o juiz é constante no recorte e fica n/d: o kappa yes/no em todo recorte menos "
          "\"todos\", e o de 4 classes nos aprovados e em cada critério. Nos reprovados, o de 4 classes se calcula "
          "porque o juiz varia entre os critérios 1, 2 e 3.", "",
          "## Por modelo", "", "| modelo | n | acordo no veredito |", "|---|---|---|"]
    for m in MODELOS:
        xs = [x for x in ok if chave[x["id"]]["modelo"] == m]
        L.append(f"| {m} | {len(xs)} | {pct(sum(chave[x['id']]['verdict_juiz'] == x['verdict'] for x in xs), len(xs))} |")
    L += ["", "## Matriz juiz (linhas) × leitor (colunas)", "", "| juiz \\ leitor | yes | no-1 | no-2 | no-3 |",
          "|---|---|---|---|---|"]
    mat = Counter((cat(chave[x["id"]]["verdict_juiz"], chave[x["id"]]["failed_juiz"]), cat(x["verdict"], x["failed"]))
                  for x in ok)
    for a in ("yes", "no-1", "no-2", "no-3"):
        L.append(f"| {a} | " + " | ".join(str(mat[(a, b)]) for b in ("yes", "no-1", "no-2", "no-3")) + " |")
    L += ["", "## Discordâncias (veredito)", "", "| ordem | id | juiz | leitor |", "|---|---|---|---|"]
    for x in sorted(ok, key=lambda x: x["ordem"]):
        k = chave[x["id"]]
        if k["verdict_juiz"] != x["verdict"]:
            L.append(f"| {x['ordem']} | `{x['id']}` | {cat(k['verdict_juiz'], k['failed_juiz'])} | "
                     f"{cat(x['verdict'], x['failed'])} |")
    ARQ["resultado"].write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Leitura cega dos vereditos do juiz pelo verificador.")
    ap.add_argument("--lotes", type=int, help="número de lotes a ler")
    ap.add_argument("--resultado", action="store_true", help="só recalcula resultado.md")
    a = ap.parse_args()
    if a.lotes:
        ler_lotes(a.lotes)
    if a.resultado:
        resultado()
