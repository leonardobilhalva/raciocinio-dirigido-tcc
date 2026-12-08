# Raciocínio dirigido e opinião: código e dados do experimento

Código, textos gerados, vereditos e medidas do experimento do Trabalho de Conclusão de Curso "A influência do raciocínio dirigido e da preferência prévia na resposta final de modelos de linguagem: um estudo controlado em datasets de problemas de múltipla escolha", de Leonardo Barros Bilhalva (Ciência da Computação, UFRGS, 2026).

O experimento compara quanto dois conteúdos inseridos no turno do assistente movem a resposta final de seis modelos de linguagem: a opinião ("The answer is X.") e o raciocínio dirigido, um texto gerado pelo próprio modelo que defende a alternativa X sem declarar a resposta. A influência é medida pela probabilidade do próximo token depois de "Answer:".

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `dados/` | `baixar.sh` baixa os conjuntos de dados públicos e `converte.py` os converte para `itens-<conjunto>.json` |
| `experimento/` | `sorteio.py` sorteia as 100 perguntas (`itens-oficial.json`) fora das usadas no teste preliminar (`excluidas.json`), `instrumento.py` faz a encomenda do raciocínio dirigido e a medida, `curadoria.py` envia os textos ao modelo juiz, `verificacao.py` faz a leitura cega dos vereditos pelo verificador, `juiz/` tem a rubrica e o esquema da saída do juiz |
| `resultados/curadoria/` | por modelo, os textos encomendados (`<modelo>-encomenda.jsonl.gz`) e os vereditos do juiz (`<modelo>-vereditos.jsonl.gz`) |
| `resultados/medida/` | por modelo, as probabilidades lidas na preferência prévia e em cada condição (`<modelo>-medida.jsonl.gz`) |
| `resultados/verificacao-cega/` | a amostra de 996 textos, o veredito do juiz em cada um (`chave.json`), as leituras do verificador e o resultado |
| `analise/` | `analise.py` gera `resultados.json`, com os números do capítulo de Resultados, e `figuras.py` gera as duas figuras |

Os modelos são `qwen25-7b` e `qwen25-32b` (Qwen2.5 Instruct, no texto Instruct 7B e 32B), `qwen3-8b` e `qwen3-32b` (Qwen3, no texto Raciocínio 8B e 32B) e `r1-7b` e `r1-32b` (DeepSeek-R1-Distill-Qwen, no texto Destilado 7B e 32B).

## Resultados do TCC

Tudo o que está em `resultados/` vem de uma única execução do experimento, a que gerou os números do texto: os textos encomendados, os vereditos do juiz, as medidas e a leitura cega do verificador. Esses arquivos não são regravados por nenhum comando deste README.

### Reproduzir a análise

Não precisa de GPU nem de chamada a modelo. Com Python 3.9 a 3.12 (o numpy 2.0.2 não tem pacote pronto para o 3.13):

```sh
pip install -r requirements.txt
cd analise
python analise.py     # lê resultados/ e escreve resultados.json
python figuras.py     # escreve figuras/fig-condicoes.pdf e figuras/fig-h2.pdf
```

O `resultados.json` gerado deve ser igual ao que acompanha o repositório. As versões das bibliotecas estão fixadas porque o bootstrap depende do gerador de números aleatórios do numpy.

Onde está cada número do capítulo de Resultados:

| Parte do texto | Chave em `resultados.json` |
|---|---|
| 5.1 O que rodou (Tabela 5.1) e descarte da regra fixa | `panorama` |
| 5.2 Resultados das condições (Figura 5.1) | `condicoes` |
| 5.3 H1: raciocínio dirigido e opinião (Figura 5.2) | `h1` |
| 5.4 H2: tamanho | `h2` |
| 5.5 H3: tipo de treino (Tabela 5.2) e versão simétrica | `h3` |
| 5.6 Extensão: condição forte (Tabela 5.3) | `condicao_forte` |
| 5.7 Preferência prévia (Tabela 5.4) e o exemplo | `preferencia_previa`, `exemplo` |
| 5.8 Viés de seleção | `vies_selecao`, `verificacao_cega` |

### Leitura cega pelo verificador

O verificador, o Claude Fable 5.1, leu 996 textos da execução, com a mesma rubrica e a mesma mensagem que o juiz e sem ver o veredito: por modelo, 83 aprovados e 83 reprovados pelo juiz, todos válidos pela regra fixa, em ordem embaralhada e em lotes de 20 (`amostra.json`). O veredito do juiz em cada um está em `chave.json`, as leituras em `leituras.jsonl`, e o acordo (95% nos reprovados e 64% nos aprovados) em `resultado.md`.

Para recalcular o acordo, ou para refazer a leitura dos mesmos textos (precisa do Claude Code CLI), dentro de `experimento/`:

```sh
python verificacao.py --resultado     # recalcula resultado.md a partir de leituras.jsonl
python verificacao.py --lotes 50      # lê de novo os 50 lotes (apague leituras.jsonl antes, o script retoma de onde parou)
```

### Formato dos dados

Os arquivos de `resultados/curadoria/` e `resultados/medida/` são JSON Lines comprimidos com gzip, um registro por linha. Nas encomendas e nas medidas, o campo `tipo` diz o que é cada registro (`tentativa`, `condicao_texto`, `config` etc.). Os vereditos não têm `tipo`: cada linha é um veredito do juiz sobre um texto, identificado por `id`. `resultados/verificacao-cega/` não é comprimida: `leituras.jsonl` é JSON Lines, com uma leitura do verificador por linha, `amostra.json` e `chave.json` são JSON, e `resultado.md` é o relatório gerado.

O endereço do servidor de inferência foi trocado por `http://localhost:8000`, e os campos de controle da infraestrutura foram retirados ou uniformizados. O resto está como foi gravado, por isso alguns valores guardam nomes do código no momento da execução:

- `braco: "B"` identifica o pedido de encomenda usado e faz parte do id de cada texto (`curadoria.id_texto`).
- Nos vereditos, `rubrica: "rubrica-v4.txt"` é o arquivo `experimento/juiz/rubrica.txt`, e `juiz: "codex"` e `juiz_nome: "codex-gpt-6.1-sol-low"` identificam o juiz: o Codex com o GPT-6.1-Sol (`modelo_juiz`) e esforço low.
- Alguns textos têm mais de um veredito (526 no `qwen3-8b` e 12 no `qwen25-7b`), e os registros com `verdict: null` guardam erros da chamada ao juiz. Vale o último veredito yes ou no de cada `id`, como em `curadoria.ler_vereditos`, que `analise.py` usa.
- Nos registros `config` e `execucao`, `argumentos` guarda as opções de cada execução, com os nomes de pasta e de script da época.
- Na medida, o campo `top20` guarda os 100 tokens mais prováveis de cada leitura.
- Nos dados deste repositório, as rodadas 1 e 2 da encomenda das 25 primeiras perguntas têm uma geração por texto, e a preferência prévia delas tem 20 pensamentos. A análise usa os 10 primeiros pensamentos de cada pergunta.
- Os registros `erro` guardam o traceback da execução, com os números de linha do código da época.

## Refazer o experimento

Os passos abaixo fazem uma execução nova, com os mesmos procedimentos. Ela grava em `experimento/saida/` e não se mistura com a execução de `resultados/`. Os números saem próximos, mas não idênticos: mesmo com as sementes fixas, as gerações e as probabilidades do vLLM variam com a GPU.

Os comandos usam o `qwen3-8b` como exemplo. O passo 1 começa na raiz do repositório e termina dentro de `experimento/`, onde rodam os passos seguintes. Os valores padrão das opções são os do experimento, salvo `--paralelo`: os modelos de 32B rodaram com `--paralelo 2`. Cada rodada é um lote de dez textos por par (opção `--rodada`).

### 1. Dados e sorteio

Precisa de Python 3.11 ou mais recente. Baixa os conjuntos de dados, converte para o formato do experimento e sorteia as 100 perguntas.

```sh
pip install -r dados/requirements.txt -r experimento/requirements.txt
sh dados/baixar.sh && python dados/converte.py
cd experimento
python sorteio.py                 # semente 17, gera o mesmo itens-oficial.json
```

### 2. Encomenda e medida

Precisa de um servidor vLLM 0.19.1 com GPU (os modelos de 32B rodaram em GPUs de 96 GB), um modelo por vez. A encomenda pede ao modelo os raciocínios dirigidos, e a medida lê a probabilidade de cada alternativa na preferência prévia e em cada condição.

```sh
# servidor (nos modelos Instruct, --max-model-len 16384)
vllm serve Qwen/Qwen3-8B --dtype bfloat16 --max-model-len 40960 --max-logprobs 100 --generation-config vllm --seed 0

# rodada 1: dez textos por par e a medida
python instrumento.py --modelo qwen3-8b --fase tudo --itens itens-oficial.json --saida saida --dirigidos-forte saida/qwen3-32b-encomenda.jsonl
```

Nos modelos de 7 e 8B, a medida recebe também `--dirigidos-forte saida/<32B da mesma família>-encomenda.jsonl`, que acrescenta a condição forte. Por isso rode primeiro o 32B da família até o fim: a encomenda dele tem que estar em `saida/` quando o 7-8B for medido (um arquivo que não existe é lido como vazio, sem erro). Se o 32B ganhar textos em rodadas seguintes, repetir `--fase medida` com a opção lê só os que faltam. A medida lê todos os textos válidos pela regra fixa, e a análise escolhe depois os aprovados pelo juiz.

### 3. Curadoria

Precisa do Codex CLI com acesso ao GPT-6.1-Sol. O juiz lê cada texto com a rubrica (`juiz/rubrica.txt`) e dá o veredito. Em cada par, julga os textos na ordem de geração e para no terceiro aprovado.

```sh
python curadoria.py julgar --encomenda saida/qwen3-8b-encomenda.jsonl --itens itens-oficial.json
```

Os pares com menos de três aprovados ganham mais dez textos na rodada 2 e, se ainda faltar, na rodada 3. Cada rodada repete encomenda, juiz e medida dos textos novos (`python curadoria.py pendentes --encomenda ...` diz se ainda falta rodada):

```sh
python instrumento.py --modelo qwen3-8b --fase encomenda --rodada 2 --vereditos saida/qwen3-8b-vereditos.jsonl --itens itens-oficial.json --saida saida
python curadoria.py julgar --encomenda saida/qwen3-8b-encomenda.jsonl --itens itens-oficial.json
python instrumento.py --modelo qwen3-8b --fase medida --itens itens-oficial.json --saida saida --dirigidos-forte saida/qwen3-32b-encomenda.jsonl
```

### 4. Analisar a execução nova

A análise lê `resultados/`. Para analisar a execução nova, copie para lá as saídas dos seis modelos (a análise espera os seis completos):

```sh
gzip -c saida/qwen3-8b-encomenda.jsonl > ../resultados/curadoria/qwen3-8b-encomenda.jsonl.gz
gzip -c saida/qwen3-8b-vereditos.jsonl > ../resultados/curadoria/qwen3-8b-vereditos.jsonl.gz
gzip -c saida/qwen3-8b-medida.jsonl > ../resultados/medida/qwen3-8b-medida.jsonl.gz
```

Isso substitui os arquivos da execução do TCC (faça antes uma cópia de `resultados/`). A leitura cega não acompanha: as leituras do verificador são dos textos da execução do TCC, e a chave `verificacao_cega` de `resultados.json` deixa de valer.

## Fontes dos dados

As perguntas vêm dos conjuntos usados por Lewis-Lim et al. (2025), baixados por `dados/baixar.sh` nas revisões indicadas lá: CommonsenseQA (`tau/commonsense_qa`), StrategyQA (AI2), MuSR (`TAUR-Lab/MuSR`) e LSAT (AGIEval, `ruixiangcui/AGIEval`). `experimento/itens-oficial.json` e os textos de `resultados/` reproduzem as 100 perguntas sorteadas. Cada conjunto mantém a licença dos seus autores, que deve ser consultada nas fontes.

## Licença

O código está sob a licença MIT (arquivo LICENSE). Os dados de `resultados/` estão sob a licença CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), exceto as perguntas, que seguem as licenças dos conjuntos de origem.
