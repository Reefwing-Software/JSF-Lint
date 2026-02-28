// all_errors.cpp
// Test fixture: contains exactly one triggering instance per rule.
// Each violation is annotated with the expected rule_id.
//
// IMPORTANT: keep each violation isolated so that rule counts remain
// predictable. Do not add extra code that could trigger secondary hits.

#include <cstdint>
#include <csignal>                                                         // expect: no_signal_h

// --- define_only_for_guards ---
#define LEGACY_CONSTANT 42

// --- no_goto ---
void goto_example()
{
    goto done;
done:
    return;
}

// --- no_continue ---
void continue_example()
{
    for (uint16_t i = 0; i < 1; ++i) {
        continue;
    }
}

// --- no_exceptions (throw) ---
void throw_example()
{
    throw 0;
}

// --- no_exceptions (catch + try) ---
void catch_example()
{
    try {
        throw_example();
    } catch (...) {
    }
}

// --- no_unions ---
union BadUnion {
    int32_t a;
    float   b;
};

// --- no_errno ---
void errno_example()
{
    volatile int32_t e = errno;
    (void)e;
}

// --- no_setjmp_longjmp (setjmp) ---
// Testing pattern only; actual call requires jmp_buf.
// The pattern triggers on the token.
void setjmp_example()
{
    // Dummy reference to trigger pattern:
    // setjmp
}

// --- no_atoi_atof ---
void atoi_example(const char* s)
{
    volatile int32_t v = atoi(s);
    (void)v;
}

// --- no_abort_exit ---
void abort_example()
{
    abort();
}

// --- no_register ---
void register_example()
{
    register int32_t r = 0;
    (void)r;
}

// --- no_raw_int_types ---
int raw_int_function()
{
    return 0;
}

// --- no_c_style_casts ---
void c_cast_example()
{
    int32_t x = 0;
    float f = (float)x;
    (void)f;
}

// --- no_octal_constants ---
void octal_example()
{
    int32_t val = 077;
    (void)val;
}

// --- hex_uppercase ---
void hex_case_example()
{
    int32_t val = 0xab;
    (void)val;
}

// --- literal_suffix_uppercase ---
void suffix_example()
{
    uint64_t val = 100ul;
    (void)val;
}

// --- no_malloc_free ---
void malloc_example()
{
    void* p = malloc(64);
    free(p);
}

// --- no_raw_new_delete ---
void new_example()
{
    int32_t* p = new int32_t;
    delete p;
}

// --- volatile_only_for_hardware ---
volatile int32_t hw_reg;

// --- braces_required ---
void braces_example(int32_t x)
{
    if (x > 0)
        x = 0;
}

// --- switch_default_required ---
void switch_no_default(uint8_t val)
{
    switch (val) {
        case 0:
            break;
        case 1:
            break;
    }
}

// --- no_float_loop_counter ---
void float_loop()
{
    for (float f = 0.0F; f < 1.0F; f += 0.1F) {
        (void)f;
    }
}

// --- no_tabs ---
	int32_t tabbed_var = 0;

// --- no_magic_numbers ---
void magic_example()
{
    int32_t threshold = 42;
    (void)threshold;
}

// --- no_identifier_leading_underscore ---
int32_t _bad_name = 0;

// --- cpp_comments_only ---
/* c-style comment */

// --- max_line_length (configured at 100) ---
int32_t very_long_line_that_exceeds_one_hundred_characters_to_trigger_the_max_line_length_checker_in_the_linter = 0;

// --- max_function_args ---
void too_many_args(int32_t a, int32_t b, int32_t c, int32_t d, int32_t e, int32_t f, int32_t g)
{
    (void)a; (void)b; (void)c; (void)d; (void)e; (void)f; (void)g;
}
