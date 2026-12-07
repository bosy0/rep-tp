# à quelle fréquence x*(y+z) == x*y + x*z ? x, y, z uniformes dans [0, 1)
# mêmes tirages que les versions c et rust

import numpy as np

N = 1_000_000
SEED = 35700


def splitmix64(seed, count):
    # le k-ième tirage vaut mix(seed + k * gamma), donc pas besoin de boucle
    k = np.arange(1, count + 1, dtype=np.uint64)
    z = np.uint64(seed) + k * np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def main():
    # x, y, z dans cet ordre pour chaque essai, comme en c et rust
    u = splitmix64(SEED, 3 * N).reshape(N, 3)

    # on garde les 53 (ou 24) bits de poids fort, la conversion est exacte
    d = (u >> np.uint64(11)).astype(np.float64) * 2.0**-53
    f = (u >> np.uint64(40)).astype(np.float32) * np.float32(2.0**-24)

    for name, v in (("double", d), ("float", f)):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        ok = int(np.count_nonzero(x * (y + z) == x * y + x * z))
        print(f"{name}: {100.0 * ok / N:.4f} % ({ok} / {N})")


if __name__ == "__main__":
    main()
