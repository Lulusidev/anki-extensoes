#!/usr/bin/env bash
# Gera dist/<extensao>.ankiaddon para cada pasta em src/. Nunca leva cache, meta.json nem imagens pessoais.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p dist
for pasta in src/*/; do
  nome=$(basename "$pasta")
  rm -f "dist/$nome.ankiaddon"
  (cd "$pasta" && zip -rq "../../dist/$nome.ankiaddon" . \
     -x "__pycache__/*" "*/__pycache__/*" "*.pyc" "meta.json" "user_files/quadro-*" "*.bak")
  echo "dist/$nome.ankiaddon"
done
