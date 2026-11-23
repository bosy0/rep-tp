#!/usr/bin/env bash
# produit answer_boldo.pdf (reproduction) et answer_repl_boldo.pdf (réplication) dans OUTPUT_DIR

set -euo pipefail
cd "$(dirname "$0")"

# dans docker les binaires sont déjà compilés (NO_BUILD=1)
[ "${NO_BUILD:-0}" = 1 ] || ./build.sh

python3 boldo.py
python3 repl_boldo.py
