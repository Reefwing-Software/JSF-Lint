// test_violations.cpp
// This file contains intentional JSF AV rule violations for demonstration.

#include <stdio.h>
#include <stdlib.h>

#define MAX_BUFFER 256
#define SQUARE(x) ((x) * (x))

int global_counter = 0;

union DataPacket {
    int raw;
    float calibrated;
};

int process_data(int a, int b, int c, int d, int e, int f, int g, int h)
{
    register int temp = a + b;

    /* This is a C-style comment that should be flagged */

    if (a > 0)
        temp += 10;

    float sensor_val = 3.14;
    for (float f = 0.0; f < sensor_val; f += 0.1) {
        printf("value: %f\n", f);
    }

    int* p = (int*)malloc(sizeof(int) * 256);
    if (!p) goto cleanup;

    try {
        *p = SQUARE(a);
    } catch (...) {
        abort();
    }

    if (sensor_val == 3.14) {
        temp = 42;
    }

    int x, y, z;

cleanup:
    free(p);
    return temp;
}
