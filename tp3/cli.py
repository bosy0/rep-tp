# exercice 3.2 : les 4 programmes (version de base : associativité, double, ==)
# appelés avec les mêmes arguments. mêmes arguments, même réponse ?
import itertools
import json
import subprocess

from derive import PROGRAMS, derive

commands = {p: derive(p, "assoc_add", "double", "exact") for p in PROGRAMS}

print("generator   interval   seed    " + "  ".join(f"{p:>11}" for p in PROGRAMS) + "  même réponse")
for gen, interval, seed in itertools.product(["splitmix64", "native"], ["unit", "thousand"],
                                             ["35700", "1"]):
    args = ["--repetitions=100000", f"--seed={seed}", f"--generator={gen}", f"--interval={interval}"]
    res = []
    for p in PROGRAMS:
        out = subprocess.run(commands[p] + args, capture_output=True, text=True, check=True).stdout
        res.append(json.loads(out)["percentage"])
    same = "oui" if len(set(res)) == 1 else "non"
    print(f"{gen:10}  {interval:9}  {seed:6}  " + "  ".join(f"{r:11.4f}" for r in res) + f"  {same}")
