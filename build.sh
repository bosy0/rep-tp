#!/usr/bin/env bash
# compile les versions c, rust et go dans build/
# ./build.sh c, ./build.sh rust ou ./build.sh go pour un seul langage (utilisé par le dockerfile)

set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

for lang in ${*:-c rust go}; do
    case "$lang" in
        c)
            gcc -O2 -Wall -o build/associativity_c c/associativity.c
            gcc -O2 -Wall -o build/banking_c c/banking.c
            ;;
        rust)
            rustc -O --edition 2021 -o build/associativity_rs rust/associativity.rs
            rustc -O --edition 2021 -o build/banking_rs rust/banking.rs
            ;;
        go)
            # programmes de la partie 4 (deepseek), binaires statiques
            CGO_ENABLED=0 go build -o build/associativity_go go/associativity.go
            CGO_ENABLED=0 go build -o build/banking_go go/banking.go
            ;;
        *)
            echo "langage inconnu : $lang" >&2
            exit 1
            ;;
    esac
done
