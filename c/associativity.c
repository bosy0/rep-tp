// à quelle fréquence x*(y+z) == x*y + x*z ? x, y, z uniformes dans [0, 1)
// mêmes tirages que les versions python et rust

#include <stdint.h>
#include <stdio.h>

#define N 1000000
#define SEED 35700

static uint64_t state = SEED;

// splitmix64 : facile à réécrire à l'identique en python et en rust
static uint64_t next(void) {
    uint64_t z = (state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

int main(void) {
    long ok_double = 0, ok_float = 0;

    for (long i = 0; i < N; i++) {
        uint64_t a = next();
        uint64_t b = next();
        uint64_t c = next();

        // 53 bits de poids fort, conversion exacte en double
        double x = (a >> 11) * 0x1p-53;
        double y = (b >> 11) * 0x1p-53;
        double z = (c >> 11) * 0x1p-53;
        if (x * (y + z) == x * y + x * z) ok_double++;

        // pareil en float avec 24 bits, sur les mêmes tirages
        float xf = (a >> 40) * 0x1p-24f;
        float yf = (b >> 40) * 0x1p-24f;
        float zf = (c >> 40) * 0x1p-24f;
        if (xf * (yf + zf) == xf * yf + xf * zf) ok_float++;
    }

    printf("double: %.4f %% (%ld / %d)\n", 100.0 * ok_double / N, ok_double, N);
    printf("float: %.4f %% (%ld / %d)\n", 100.0 * ok_float / N, ok_float, N);
    return 0;
}
