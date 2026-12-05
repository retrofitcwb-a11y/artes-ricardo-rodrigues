#!/bin/bash
# Gera a arte padrão e todos os 21 posts do Lote 1 em PNG 1080x1440.
# Sem custo: usa o Chromium headless da máquina. Não usa Canva nem IA.
set -e
cd "$(dirname "$0")"
python3 generate.py --arte-padrao
python3 generate.py --all
echo "Pronto. Imagens em output/"
