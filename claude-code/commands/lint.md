---
description: Run JSF AV C++ linter on project source files
---

Run the embedded AI book linter on the target files specified by the user.
If no target is specified, lint the entire `src/` directory.

Steps:
1. Run `python3 jsf_lint.py <target> --format text` from the project root.
2. Group the output by severity: errors first, then warnings, then info.
3. For each error-severity violation, propose a concrete one-line fix.
4. For warnings, summarise the pattern and suggest whether the rule should be suppressed or the code changed.
5. Report the total counts at the end.

If the linter reports zero violations, confirm the code is clean against the active ruleset.
