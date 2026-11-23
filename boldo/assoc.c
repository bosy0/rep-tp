// diapo 49 : delta + 1 + (-1) avec delta = 2^-p (p = 24 en float, 53 en double)
// affiche (delta + 1) - 1 puis delta + (1 - 1)
#include <stdio.h>

int main(void) {
    // volatile sinon gcc calcule tout à la compilation
    volatile float df = 0x1p-24f, onef = 1.0f;
    volatile double dd = 0x1p-53, oned = 1.0;
    float gf = (df + onef) - onef, hf = df + (onef - onef);
    double gd = (dd + oned) - oned, hd = dd + (oned - oned);
    printf("float %a %a\n", (double)gf, (double)hf);
    printf("double %a %a\n", gd, hd);
    return 0;
}
