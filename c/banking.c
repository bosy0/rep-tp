// le banquier, en double et en float

#include <math.h>
#include <stdio.h>

int main(void) {
    double d = M_E;
    float f = (float)M_E;

    for (int n = 1; n <= 50; n++) {
        d = (d - 1) * n;
        f = (f - 1) * n;
    }
    // 1 euro de frais à la fin
    d -= 1;
    f -= 1;

    printf("double: %.16e\n", d);
    printf("float: %.8e\n", (double)f);
    return 0;
}
