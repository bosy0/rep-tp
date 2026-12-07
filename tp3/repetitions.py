# exercice 3.1 : plusieurs nombres de répétitions dans une seule exécution
# même calcul que le tp1 (associativité, double, [0, 1)), avec 20 graines pour voir la dispersion
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from associativity import splitmix64

SEEDS = range(35700, 35720)


def percentage(seed, n):
    u = splitmix64(seed, 3 * n).reshape(n, 3)
    x, y, z = ((u >> np.uint64(11)).astype(np.float64) * 2.0**-53).T
    return 100.0 * np.count_nonzero((x + y) + z == x + (y + z)) / n


print("repetitions  graine 35700  min (20 graines)  max  écart type")
for n in (100, 1_000, 10_000, 100_000, 1_000_000):
    p = [percentage(s, n) for s in SEEDS]
    print(f"{n:>11}  {p[0]:12.4f}  {min(p):16.4f}  {max(p):7.4f}  {np.std(p):10.4f}")
