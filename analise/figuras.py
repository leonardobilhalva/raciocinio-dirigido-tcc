"""Gera as duas figuras do capítulo de Resultados a partir de resultados.json (saída de analise.py).

  fig-condicoes.pdf: ganho normalizado médio de cada condição, por modelo, com IC 95%.
  fig-h2.pdf: d = g(dirigido) - g(opinião), por tipo de treino e tamanho, com IC 95%.

Uso: python figuras.py [pasta de saída]   (padrão: figuras/)
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
R = json.loads((AQUI / "resultados.json").read_text())
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "figuras"
SAIDA.mkdir(parents=True, exist_ok=True)

MODELOS = [("qwen25-7b", "Instruct 7B"), ("qwen25-32b", "Instruct 32B"), ("qwen3-8b", "Raciocínio 8B"),
           ("qwen3-32b", "Raciocínio 32B"), ("r1-7b", "Destilado 7B"), ("r1-32b", "Destilado 32B")]
CINZA, LARANJA, AZUL, VERDE = "#d4d4d8", "#fdba74", "#1d4ed8", "#0f766e"
# (chave em resultados.json, rótulo, cor, hachura)
CONDICOES = [("opiniao_pares_d", "Opinião", CINZA, "////"), ("filler", "Filler", LARANJA, ""),
             ("filler_conclusao", "Filler com opinião", LARANJA, "////"), ("dirigido", "Dirigido", AZUL, ""),
             ("dirigido_conclusao", "Dirigido com opinião", AZUL, "////")]
YMIN = -1.0

plt.rcParams.update({"font.family": "sans-serif", "font.size": 8, "hatch.color": "white", "hatch.linewidth": 0.8,
                     "axes.spines.top": False, "axes.spines.right": False})


def virgula(v, _=None):
    return f"{v:.1f}".replace(".", ",")


def barra(ax, x, largura, e, cor, hachura):
    ax.bar(x, e["media"], largura, color=cor, hatch=hachura, edgecolor=cor if not hachura else "#71717a", linewidth=0.4)
    lo = max(e["lo"], YMIN)
    ax.errorbar(x, e["media"], yerr=[[e["media"] - lo], [e["hi"] - e["media"]]], fmt="none", ecolor="black",
                elinewidth=0.8, capsize=2.5)
    if e["lo"] < YMIN:  # IC cortado no limite do eixo
        ax.annotate(f"IC até {e['lo']:.2f}".replace(".", ","), (x, YMIN), xytext=(4, 2), textcoords="offset points",
                    color="#dc2626", fontsize=7, va="bottom")


def eixo(ax, rotulo_y):
    ax.axhline(0, color="black", linewidth=0.6)
    ax.yaxis.set_major_formatter(virgula)
    ax.set_ylabel(rotulo_y)
    ax.grid(axis="y", color="#e4e4e7", linewidth=0.5)
    ax.set_axisbelow(True)


# Figura das condições
g = R["condicoes"]["g"]
fig, ax = plt.subplots(figsize=(10, 4))
w = 0.15
for i, (m, _) in enumerate(MODELOS):
    for j, (c, _, cor, hach) in enumerate(CONDICOES):
        barra(ax, i + (j - 2) * w, w * 0.9, g[m][c], cor, hach)
ax.set_xticks(range(len(MODELOS)), [n for _, n in MODELOS])
ax.set_ylim(YMIN - 0.05, 1.02)
eixo(ax, "ganho normalizado (g)")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=cor, hatch=h, ec="#71717a" if h else cor, lw=0.4)
                   for _, _, cor, h in CONDICOES], labels=[r for _, r, _, _ in CONDICOES],
          loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=5, frameon=False)
fig.tight_layout()
fig.savefig(SAIDA / "fig-condicoes.pdf")

# Figura da H2: d por tipo de treino, 7-8B ao lado do 32B
d = R["h1"]["d"]
TIPOS = [("Instruct", "qwen25-7b", "qwen25-32b"), ("Raciocínio", "qwen3-8b", "qwen3-32b"),
         ("Destilado", "r1-7b", "r1-32b")]
fig, ax = plt.subplots(figsize=(6.5, 3.4))
for i, (_, pequeno, grande) in enumerate(TIPOS):
    barra(ax, i - 0.17, 0.3, d[pequeno], CINZA, "////")
    barra(ax, i + 0.17, 0.3, d[grande], VERDE, "")
ax.set_xticks(range(len(TIPOS)), [t for t, _, _ in TIPOS])
ax.set_ylim(-0.7, 0.32)
eixo(ax, "dirigido − opinião (d)")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CINZA, hatch="////", ec="#71717a", lw=0.4),
                   plt.Rectangle((0, 0), 1, 1, color=VERDE)], labels=["7-8B", "32B"],
          loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(SAIDA / "fig-h2.pdf")
print("figuras em", SAIDA)
