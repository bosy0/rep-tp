# exercice 3.3 : la propriété et le type sont des trous des templates,
# on génère toutes les variantes des 4 programmes et on les lance avec les mêmes arguments
import itertools
import json
import subprocess

from derive import PROGRAMS, PROPERTIES, derive

args = ["--repetitions=100000", "--seed=35700", "--generator=splitmix64", "--interval=unit"]

print("property   type    " + "  ".join(f"{p:>11}" for p in PROGRAMS))
for prop, type_ in itertools.product(PROPERTIES, ["double", "float"]):
    res = []
    for p in PROGRAMS:
        out = subprocess.run(derive(p, prop, type_, "exact") + args, capture_output=True, text=True,
                             check=True).stdout
        res.append(json.loads(out)["percentage"])
    print(f"{prop:9}  {type_:6}  " + "  ".join(f"{r:11.4f}" for r in res))
