# le banquier : on part de e euros, l'année n on retire 1 puis on multiplie par n,
# et au bout de 50 ans on paie 1 euro de frais

import math
from decimal import Decimal, getcontext

import numpy as np


def bank(t, e):
    money = t(e)
    for n in range(1, 51):
        money = (money - t(1)) * t(n)
    return money - t(1)


def main():
    d = bank(float, math.e)
    f = bank(np.float32, math.e)
    print(f"double: {d:.16e}")
    print(f"float: {float(f):.8e}")

    # valeur de référence en décimal sur 100 chiffres
    getcontext().prec = 100
    r = bank(Decimal, Decimal(1).exp())
    print(f"decimal: {r:.16e}")


if __name__ == "__main__":
    main()
