#!/usr/bin/env bash
# compile les programmes c de l'exposé dans build/, avec plusieurs jeux d'options
# sse : options par défaut sur x86-64 ; x87 : calculs en 80 bits ; fma : multiplication-addition fusionnée

set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

cc() { gcc -Wall "$@" -lm; }

cc -O2 -DREAL=float -o build/orient_float_sse orient.c
cc -O0 -DREAL=float -o build/orient_float_O0 orient.c
cc -O2 -DREAL=float -mfpmath=387 -o build/orient_float_x87 orient.c
cc -O2 -DREAL=float -mfma -ffp-contract=fast -o build/orient_float_fma orient.c
cc -O2 -DREAL=double -o build/orient_double_sse orient.c

for v in sse x87; do
    flags=""
    [ "$v" = x87 ] && flags="-mfpmath=387"
    cc -O2 $flags -o build/precision_$v precision.c
    cc -O2 $flags -o build/assoc_$v assoc.c
    cc -O2 $flags -o build/banking_$v ../c/banking.c
done
cc -O2 -o build/banking_long banking_long.c
gcc --version | head -1 > build/versions.txt
