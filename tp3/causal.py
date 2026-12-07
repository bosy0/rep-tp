# partie 8 : expériences ciblées pour tester les explications causales.
# à chaque fois un seul facteur change, tout le reste est fixé (associativité de +, double,
# 1 000 000 d'essais), et on répète sur 5 graines
#   python tp3/causal.py -o results/x86_64-py3.14/causal.csv
import argparse
import csv
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from associativity import splitmix64
from derive import derive

N = 1_000_000
SEEDS = [35700, 1, 2, 3, 4]


def holds(v):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    return 100.0 * np.count_nonzero((x + y) + z == x + (y + z)) / len(v)


def bits(seed):
    # rand() en c ne donne que 31 bits : est-ce le nombre de bits qui fait monter à 100 % ?
    u = splitmix64(seed, 3 * N).reshape(N, 3)
    for k in (16, 24, 31, 40, 48, 50, 51, 52, 53):
        yield k, holds((u >> np.uint64(64 - k)).astype(np.float64) * 2.0**-k)


def granularity(seed):
    # rand.Float64 de go vaut Int63() / 2^63 arrondi en double : près de 0 les nombres ont
    # plus de bits significatifs que des multiples de 2^-53. même suite, seule la conversion change
    u = splitmix64(seed, 3 * N).reshape(N, 3)
    yield "multiples de 2^-53", holds((u >> np.uint64(11)).astype(np.float64) * 2.0**-53)
    yield "comme go (int63 / 2^63)", holds((u >> np.uint64(1)).astype(np.float64) / 2.0**63)


def scale(seed):
    # x1000 donne 74,5 % au lieu de 82,9 % : multiplier par une puissance de 2 est exact
    u = splitmix64(seed, 3 * N).reshape(N, 3)
    d = (u >> np.uint64(11)).astype(np.float64) * 2.0**-53
    for s in (1, 2, 3, 10, 1000, 1024):
        yield s, holds(d * s)


def interval_float(seed):
    # en float sur [-1e10, 1e10) : a + (b - a) * u en deux arrondis (x86) ou en un seul (fma sur arm).
    # en double le produit est exact, donc on a le résultat fusionné en arrondissant une fois en float
    u = ((splitmix64(seed, 3 * N) >> np.uint64(40)).astype(np.float32) * np.float32(2.0**-24)).reshape(N, 3)
    a, w = np.float32(-1e10), np.float32(2e10)
    yield "deux arrondis", holds(a + w * u)
    yield "un arrondi (fma)", holds((np.float64(a) + np.float64(w) * u).astype(np.float32))


def compiled(prop, flags):
    # même source c, seules les options de gcc changent
    def run(seed):
        for f in flags:
            cmd = derive("mine_c", prop, "double", "exact", f) + [f"--seed={seed}", f"--repetitions={N}"]
            yield f, json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)["percentage"]
    return run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()

    experiments = {"bits": bits, "granularity": granularity, "scale": scale, "interval_float": interval_float,
                   "contraction_distrib": compiled("distrib", ["nocontract", "O2"])}
    if platform.machine() == "x86_64":
        experiments["contraction_distrib"] = compiled("distrib", ["nocontract", "O2", "fma"])
        experiments["x87_assoc"] = compiled("assoc_add", ["O2", "x87"])

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "setting", "seed", "percentage", "arch", "python"])
        for name, exp in experiments.items():
            for seed in SEEDS:
                for setting, p in exp(seed):
                    w.writerow([name, setting, seed, p, platform.machine(), platform.python_version()])
            print(name, flush=True)


if __name__ == "__main__":
    main()
