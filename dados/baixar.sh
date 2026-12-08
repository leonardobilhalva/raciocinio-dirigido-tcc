#!/bin/sh
# Baixa as fontes públicas dos datasets do Lewis-Lim et al. (2025) em brutos/, nas revisões fixadas.
set -e
mkdir -p "$(dirname "$0")/brutos" && cd "$(dirname "$0")/brutos"
HF=https://huggingface.co/datasets
mkdir -p csqa strategyqa musr agieval
curl -sfL -o csqa/validation.parquet \
  "$HF/tau/commonsense_qa/resolve/94630fe30dad47192a8546eb75f094926d47e155/data/validation-00000-of-00001.parquet"
for f in murder_mystery object_placements team_allocation; do
  curl -sfL -o musr/$f.csv "$HF/TAUR-Lab/MuSR/resolve/7c365b439a222150f317764d4f16ae6c96d7d94a/$f.csv"
done
G=https://raw.githubusercontent.com/ruixiangcui/AGIEval/84ab72d94318290aad2e4ec820d535a95a1f7552/data/v1_1
for s in ar lr rc; do curl -sfL -o agieval/lsat-$s.jsonl "$G/lsat-$s.jsonl"; done
TMP=$(mktemp -d)
curl -sfL -o "$TMP/sqa.zip" https://storage.googleapis.com/ai2i/strategyqa/data/strategyqa_dataset.zip
unzip -o -q "$TMP/sqa.zip" strategyqa_train.json -d strategyqa
rm -rf "$TMP"
shasum -a 256 */*
