# Embedded AI Book - C++ Coding Standards

## Linter

This project uses a custom C++ linter based on simplified JSF AV (Joint Strike Fighter Air Vehicle) coding standards, adapted for embedded AI and edge deployment contexts.

### Running the Linter

Lint a single file:
```bash
python3 jsf_lint.py path/to/file.cpp
```

Lint an entire directory:
```bash
python3 jsf_lint.py src/
```

JSON output (for tooling integration):
```bash
python3 jsf_lint.py src/ --format json
```

GitHub Actions annotation format:
```bash
python3 jsf_lint.py src/ --format github --error-exit
```

### Rule Configuration

All rules are defined in `linter_rules.yaml`. To modify a rule:
- Set `enabled: false` to disable it
- Change `severity` to `error`, `warning`, or `info`
- Adjust `params` for threshold-based rules (line length, function size, etc.)

### Inline Suppressions

Suppress a specific rule on a single line:
```cpp
int x = 42; // NOLINT(no_magic_numbers)
```

### Coding Standards Summary

When writing or reviewing C++ code in this project, enforce the following:

1. **No dynamic allocation after init** - Use static allocation, stack, or memory pools
2. **No exceptions** - Use error codes or result types
3. **No goto/continue** - Use structured control flow
4. **Fixed-width types only** - Use `int32_t`, `uint8_t`, etc., never bare `int`
5. **No C-style casts** - Use `static_cast<>`, `reinterpret_cast<>`, etc.
6. **No malloc/free** - Use RAII or static buffers
7. **No magic numbers** - Define all constants with `constexpr` or `const`
8. **Braces always required** - Even for single-line if/for/while bodies
9. **No recursion** - Embedded stacks are bounded
10. **100 line function limit** - Decompose complex logic
