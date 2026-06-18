#include <stdio.h>

int main(void) {
    int x, y, z;
    x = 4;
    y = 2;
    z = (x * y);
    do {
        printf("%d\n", z);
        if (z == 4) {
            printf("%d\n", 123);
        }
        z = (z - 1);
    } while (z > 0);
    return 0;
}
