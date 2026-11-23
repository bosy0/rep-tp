// banquier en long double (80 bits sur x86, 64 bits de mantisse)
#include <math.h>
#include <stdio.h>

int main(void) {
    long double a = expl(1.0L);
    for (int n = 1; n <= 50; n++)
        a = (a - 1) * n;
    a -= 1;
    printf("%.16Le\n", a);
    return 0;
}
