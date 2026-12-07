# tirages du tp1 ramenés sur d'autres intervalles, comme random.uniform : a + (b - a) * u
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from associativity import N, SEED, splitmix64

u = splitmix64(SEED, 3 * N).reshape(N, 3)
d = (u >> np.uint64(11)).astype(np.float64) * 2.0**-53
for a, b in ((0, 1), (0, 1e10), (-1e10, 1e10), (-1, 1)):
    x, y, z = (a + (b - a) * d).T
    ok = np.count_nonzero((x + y) + z == x + (y + z))
    print(f"[{a:g}, {b:g}) : {100.0 * ok / N:.4f} %")
