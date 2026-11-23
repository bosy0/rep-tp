# mêmes tirages que le tp1, multipliés par 1, 1000 et 1024
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from associativity import N, SEED, splitmix64

u = splitmix64(SEED, 3 * N).reshape(N, 3)
d = (u >> np.uint64(11)).astype(np.float64) * 2.0**-53
for k in (1, 1000, 1024):
    x, y, z = (d * k).T
    ok = np.count_nonzero((x + y) + z == x + (y + z))
    print(f"x{k}: {100.0 * ok / N:.4f} %")
