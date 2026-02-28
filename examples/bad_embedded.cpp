// Copyright (c) 2026 David Such
// 
// This software is released under the MIT License.
// https://opensource.org/licenses/MIT

#include <stdlib.h>

#define BUFFER_SIZE 256

union SensorPacket {
    int raw;
    float calibrated;
};

int process(int a, int b, int c, int d, int e, int f, int g, int h)
{
    int* p = (int*)malloc(sizeof(int) * 256);
    if (!p) goto cleanup;

    try {
        *p = a + b;
    } catch (...) {
        abort();
    }

    if (a > 0)
        *p = 42;

cleanup:
    free(p);
    return *p;
}