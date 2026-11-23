// diapo 50 : z = 1 + (2^-53 + 2^-64)
// donne 1 + 2^-52 en binary64, mais 1 si le calcul passe par le binary80 (x87)
#include <stdio.h>

int main(void) {
    volatile double x = 1.0;
    volatile double y = 0x1p-53 + 0x1p-64;
    volatile double z = x + y;
    printf("%a\n", z);
    return 0;
}
