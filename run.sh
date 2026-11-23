#!/usr/bin/env bash
# lance les deux problèmes en python, c et rust
# les réponses vont dans OUTPUT_DIR/answer_associativity.txt et answer_banking.txt
# (OUTPUT_DIR vaut par défaut le dossier du dépôt)

set -euo pipefail
out="${OUTPUT_DIR:-$(dirname "$0")}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
cd "$(dirname "$0")"

# dans docker les binaires sont déjà compilés (NO_BUILD=1)
[ "${NO_BUILD:-0}" = 1 ] || ./build.sh

for prog in associativity banking; do
    {
        echo "== python"
        python3 "python/$prog.py"
        echo "== c"
        "./build/${prog}_c"
        echo "== rust"
        "./build/${prog}_rs"
    } | tee "$out/answer_$prog.txt"
done

# partie 4 : programmes go écrits par deepseek, utilisés tels quels
./build/associativity_go | tee "$out/answer_associativity_llm.txt"
./build/banking_go | tee "$out/answer_banking_llm.txt"
