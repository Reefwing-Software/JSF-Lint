// suppressions.cpp
// Test fixture: every line that would violate a rule has a NOLINT
// suppression. The expected violation count is zero.

#include <cstdint>

#define HW_BASE_ADDR 0x40000000 // NOLINT(define_only_for_guards)

union RegOverlay { // NOLINT(no_unions)
    int32_t word;
    uint8_t bytes[4];
};

int unsuppressed_raw_int_to_verify_filter_works()  // no suppression here
{
    return 0;
}

void goto_suppressed()
{
    goto end; // NOLINT(no_goto)
end:
    return;
}

void continue_suppressed()
{
    for (uint16_t i = 0; i < 1; ++i) {
        continue; // NOLINT(no_continue)
    }
}

void throw_suppressed()
{
    throw 0; // NOLINT(no_exceptions)
}

void errno_suppressed()
{
    volatile int32_t e = errno; // NOLINT(no_errno)
    (void)e;
}

void atoi_suppressed(const char* s)
{
    volatile int32_t v = atoi(s); // NOLINT(no_atoi_atof)
    (void)v;
}

void abort_suppressed()
{
    abort(); // NOLINT(no_abort_exit)
}

void register_suppressed()
{
    register int32_t r = 0; // NOLINT(no_register)
    (void)r;
}

void c_cast_suppressed()
{
    int32_t x = 0;
    float f = (float)x; // NOLINT(no_c_style_casts)
    (void)f;
}

void octal_suppressed()
{
    int32_t val = 077; // NOLINT(no_octal_constants)
    (void)val;
}

void malloc_suppressed()
{
    void* p = malloc(64); // NOLINT(no_malloc_free)
    free(p); // NOLINT(no_malloc_free)
}

void new_suppressed()
{
    int32_t* p = new int32_t; // NOLINT(no_raw_new_delete)
    delete p; // NOLINT(no_raw_new_delete)
}

volatile int32_t hw_reg_suppressed; // NOLINT(volatile_only_for_hardware)

void braces_suppressed(int32_t x)
{
    if (x > 0) // NOLINT(braces_required)
        x = 0;
}

void magic_suppressed()
{
    int32_t threshold = 42; // NOLINT(no_magic_numbers)
    (void)threshold;
}

/* c-style suppressed */ // NOLINT(cpp_comments_only)
