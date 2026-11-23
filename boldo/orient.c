// orientation de 3 points (diapos 15 à 17) : signe du déterminant, affiché + 0 ou -
// p parcourt 65 x 65 flottants consécutifs autour de (1.5, 1.5), l'image de la diapo 17
// fait 65 x 65 pixels. q = (8.1, 8.1), r = (12.1, 12.1). la première ligne est le haut
#include <stdio.h>

#ifndef REAL
#define REAL float
#endif

#ifndef N
#define N 65
#endif

static int orient(REAL px, REAL py, REAL qx, REAL qy, REAL rx, REAL ry) {
    REAL det = (qx - px) * (ry - py)
             - (qy - py) * (rx - px);
    if (det > 0) return 1;
    if (det < 0) return -1;
    return 0;
}

int main(void) {
    // ulp de 1.5 : 2^-23 en float, 2^-52 en double
    REAL ulp = sizeof(REAL) == 4 ? 0x1p-23 : 0x1p-52;
    REAL q = sizeof(REAL) == 4 ? 8.1f : 8.1;
    REAL r = sizeof(REAL) == 4 ? 12.1f : 12.1;

    for (int j = N - 1; j >= 0; j--) {
        for (int i = 0; i < N; i++) {
            REAL px = 1.5 + (i - N / 2) * ulp;
            REAL py = 1.5 + (j - N / 2) * ulp;
            putchar("-0+"[orient(px, py, q, q, r, r) + 1]);
        }
        putchar('\n');
    }
    return 0;
}
