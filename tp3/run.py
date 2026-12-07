# partie 6 : lance plusieurs fois chaque configuration des échantillons, une ligne de csv par lancement
#   python tp3/run.py configs/sample.csv configs/pairwise.csv --runs 5 -o results/x86_64-py3.14/results.csv
# Arch et PythonVersion de l'échantillon sont ignorées : chaque configuration tourne dans les
# 4 environnements de la matrice, et le csv note l'environnement réel
import argparse
import csv
import json
import os
import platform
import subprocess
from pathlib import Path

import numpy as np

from derive import derive

# noms des features du modèle -> valeurs passées aux programmes
VALUES = {
    "MinePython": "mine_python", "MineC": "mine_c", "LlmGo": "llm_go", "LlmPython": "llm_python",
    "O2": "O2", "O0": "O0", "FastMath": "fastmath", "NoContract": "nocontract", "X87": "x87", "FMA": "fma",
    "AssocAdd": "assoc_add", "AssocMul": "assoc_mul", "Distrib": "distrib", "Inverse": "inverse",
    "Double": "double", "Float": "float", "Exact": "exact", "Tolerance": "tolerance",
    "Unit": "unit", "Thousand": "thousand", "Big": "big", "Symmetric": "symmetric",
    "SplitMix64": "splitmix64", "Native": "native", "FixedSeed": "35700", "ClockSeed": "clock",
    "R100": "100", "R10k": "10000", "R1M": "1000000", "R10M": "10000000",
}


def version(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()[0]


def environment():
    os_name = "?"
    for line in Path("/etc/os-release").read_text().splitlines():
        if line.startswith("PRETTY_NAME="):
            os_name = line.split("=", 1)[1].strip('"')
    return {
        "arch": platform.machine(),
        "os": os_name,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "gcc": version(["gcc", "--version"]),
        "go": version(["go", "version"]),
        # variables de github actions, vides en local
        "runner_image": f"{os.environ.get('ImageOS', '')} {os.environ.get('ImageVersion', '')}".strip(),
        "commit": os.environ.get("GITHUB_SHA", ""),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("samples", nargs="+")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()

    env = environment()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    writer = None
    with out.open("w", newline="") as f:
        for sample in args.samples:
            for row in csv.DictReader(open(sample)):
                # contraintes du modèle : X87 => X86_64, FMA => X86_64
                if row["CFlags"] in ("X87", "FMA") and env["arch"] != "x86_64":
                    continue
                del row["Arch"], row["PythonVersion"]
                cflags = VALUES.get(row["CFlags"], "O2")
                cmd = derive(VALUES[row["Program"]], VALUES[row["Property"]], VALUES[row["Precision"]],
                             VALUES[row["Comparison"]], cflags)
                cmd += [f"--repetitions={VALUES[row['Repetitions']]}", f"--seed={VALUES[row['Seed']]}",
                        f"--generator={VALUES[row['Generator']]}", f"--interval={VALUES[row['Interval']]}"]
                for run in range(1, args.runs + 1):
                    res = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
                    # variante dérivée + arguments, avec la graine vraiment utilisée
                    rerun = " ".join([Path(cmd[-5]).name, cmd[-4], f"--seed={res['seed']}", cmd[-2], cmd[-1]])
                    line = {**row, "run": run, "seed_used": res["seed"], "holds": res["holds"],
                            "percentage": res["percentage"], "command": rerun, **env}
                    if writer is None:
                        writer = csv.DictWriter(f, fieldnames=line.keys())
                        writer.writeheader()
                    writer.writerow(line)
                print(row["config_id"], f"{res['percentage']:.4f}", flush=True)


if __name__ == "__main__":
    main()
