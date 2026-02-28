#!/usr/bin/env python3
"""
test_checkers.py - Unit tests for jsf_lint rule checkers.

Run from the repository root:
    python3 -m pytest tests/test_checkers.py -v

Or without pytest:
    python3 tests/test_checkers.py
"""

import json
import os
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
LINTER = REPO_ROOT / "jsf_lint.py"
CONFIG = REPO_ROOT / "linter_rules.yaml"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run_linter(target: str, config: str = str(CONFIG)) -> dict:
    """Run jsf_lint.py on a target and return parsed JSON output."""
    result = subprocess.run(
        [sys.executable, str(LINTER), target, "--config", config, "--format", "json"],
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def violation_counts(data: dict) -> Counter:
    """Return a Counter mapping rule_id to number of violations."""
    return Counter(v["rule_id"] for v in data["violations"])


def violations_for_rule(data: dict, rule_id: str) -> list[dict]:
    """Return all violations matching a given rule_id."""
    return [v for v in data["violations"] if v["rule_id"] == rule_id]


# ===================================================================
# Test: Clean Fixture
# ===================================================================

class TestCleanFixture(unittest.TestCase):
    """The clean fixture shall produce zero violations."""

    @classmethod
    def setUpClass(cls):
        cls.data = run_linter(str(FIXTURES / "clean.cpp"))

    def test_zero_violations(self):
        self.assertEqual(len(self.data["violations"]), 0)

    def test_file_was_checked(self):
        self.assertEqual(self.data["files_checked"], 1)

    def test_zero_errors(self):
        self.assertEqual(self.data["errors"], 0)

    def test_zero_warnings(self):
        self.assertEqual(self.data["warnings"], 0)

    def test_zero_infos(self):
        self.assertEqual(self.data["infos"], 0)


# ===================================================================
# Test: All Errors Fixture
# ===================================================================

class TestAllErrorsFixture(unittest.TestCase):
    """
    The all_errors fixture contains known violations.
    Each test verifies that a specific rule fires the expected number
    of times.
    """

    # Expected violation counts per rule.
    # These are derived from the fixture content and must be updated
    # if the fixture changes.
    EXPECTED_COUNTS = {
        "braces_required": 1,
        "cpp_comments_only": 1,
        "define_only_for_guards": 1,
        "hex_uppercase": 1,
        "literal_suffix_uppercase": 1,
        "max_line_length": 1,
        "no_abort_exit": 1,
        "no_atoi_atof": 1,
        "no_c_style_casts": 1,
        "no_continue": 1,
        "no_errno": 1,
        "no_exceptions": 3,           # throw + try + catch
        "no_float_loop_counter": 1,
        "no_goto": 1,
        "no_identifier_leading_underscore": 1,
        "no_magic_numbers": 5,        # 077, 100ul, 64, 0.1F, 42
        "no_malloc_free": 2,          # malloc + free
        "no_octal_constants": 1,
        "no_raw_int_types": 1,
        "no_raw_new_delete": 2,       # new + delete
        "no_register": 1,
        "no_signal_h": 1,
        "no_tabs": 1,
        "no_unions": 1,
        "volatile_only_for_hardware": 3,  # three volatile usages
    }

    EXPECTED_TOTAL = sum(EXPECTED_COUNTS.values())

    @classmethod
    def setUpClass(cls):
        cls.data = run_linter(str(FIXTURES / "all_errors.cpp"))
        cls.counts = violation_counts(cls.data)

    def test_total_violation_count(self):
        self.assertEqual(
            len(self.data["violations"]),
            self.EXPECTED_TOTAL,
            f"Expected {self.EXPECTED_TOTAL} total violations, "
            f"got {len(self.data['violations'])}.",
        )

    def test_all_expected_rules_fire(self):
        """Every rule in the expected set must appear in the results."""
        missing = set(self.EXPECTED_COUNTS) - set(self.counts)
        self.assertEqual(
            missing,
            set(),
            f"Rules that should have fired but did not: {missing}",
        )

    def test_no_unexpected_rules(self):
        """No rules should fire beyond the expected set."""
        unexpected = set(self.counts) - set(self.EXPECTED_COUNTS)
        self.assertEqual(
            unexpected,
            set(),
            f"Unexpected rules fired: {unexpected}",
        )


# Generate one test per rule for exact count verification.
def _make_count_test(rule_id, expected):
    def test(self):
        actual = self.counts.get(rule_id, 0)
        self.assertEqual(
            actual,
            expected,
            f"Rule '{rule_id}': expected {expected} violations, got {actual}.",
        )
    test.__name__ = f"test_count_{rule_id}"
    test.__doc__ = f"{rule_id} fires exactly {expected} time(s)."
    return test


for _rule, _count in TestAllErrorsFixture.EXPECTED_COUNTS.items():
    setattr(TestAllErrorsFixture, f"test_count_{_rule}", _make_count_test(_rule, _count))


# ===================================================================
# Test: Suppression Fixture
# ===================================================================

class TestSuppressionFixture(unittest.TestCase):
    """
    The suppression fixture uses NOLINT comments. All violations except
    the deliberately unsuppressed raw int should be suppressed.
    """

    @classmethod
    def setUpClass(cls):
        cls.data = run_linter(str(FIXTURES / "suppressions.cpp"))
        cls.counts = violation_counts(cls.data)

    def test_only_unsuppressed_violation_remains(self):
        """Only the deliberately unsuppressed no_raw_int_types fires."""
        self.assertEqual(len(self.data["violations"]), 1)

    def test_unsuppressed_rule_is_raw_int(self):
        self.assertIn("no_raw_int_types", self.counts)

    def test_no_goto_suppressed(self):
        self.assertNotIn("no_goto", self.counts)

    def test_no_continue_suppressed(self):
        self.assertNotIn("no_continue", self.counts)

    def test_no_exceptions_suppressed(self):
        self.assertNotIn("no_exceptions", self.counts)

    def test_no_unions_suppressed(self):
        self.assertNotIn("no_unions", self.counts)

    def test_no_errno_suppressed(self):
        self.assertNotIn("no_errno", self.counts)

    def test_no_abort_exit_suppressed(self):
        self.assertNotIn("no_abort_exit", self.counts)

    def test_no_malloc_free_suppressed(self):
        self.assertNotIn("no_malloc_free", self.counts)

    def test_no_magic_numbers_suppressed(self):
        self.assertNotIn("no_magic_numbers", self.counts)

    def test_braces_required_suppressed(self):
        self.assertNotIn("braces_required", self.counts)

    def test_define_only_for_guards_suppressed(self):
        self.assertNotIn("define_only_for_guards", self.counts)

    def test_cpp_comments_only_suppressed(self):
        self.assertNotIn("cpp_comments_only", self.counts)


# ===================================================================
# Test: Severity Classification
# ===================================================================

class TestSeverityClassification(unittest.TestCase):
    """Verify that violations carry the correct severity level."""

    @classmethod
    def setUpClass(cls):
        cls.data = run_linter(str(FIXTURES / "all_errors.cpp"))

    def _severity_for(self, rule_id):
        matches = violations_for_rule(self.data, rule_id)
        self.assertGreater(len(matches), 0, f"No violations for {rule_id}")
        return matches[0]["severity"]

    def test_no_goto_is_error(self):
        self.assertEqual(self._severity_for("no_goto"), "error")

    def test_no_exceptions_is_error(self):
        self.assertEqual(self._severity_for("no_exceptions"), "error")

    def test_no_malloc_free_is_error(self):
        self.assertEqual(self._severity_for("no_malloc_free"), "error")

    def test_no_unions_is_error(self):
        self.assertEqual(self._severity_for("no_unions"), "error")

    def test_braces_required_is_error(self):
        self.assertEqual(self._severity_for("braces_required"), "error")

    def test_no_c_style_casts_is_error(self):
        self.assertEqual(self._severity_for("no_c_style_casts"), "error")

    def test_no_magic_numbers_is_warning(self):
        self.assertEqual(self._severity_for("no_magic_numbers"), "warning")

    def test_no_raw_int_types_is_warning(self):
        self.assertEqual(self._severity_for("no_raw_int_types"), "warning")

    def test_cpp_comments_only_is_info(self):
        self.assertEqual(self._severity_for("cpp_comments_only"), "info")

    def test_no_tabs_is_info(self):
        self.assertEqual(self._severity_for("no_tabs"), "info")

    def test_no_register_is_info(self):
        self.assertEqual(self._severity_for("no_register"), "info")


# ===================================================================
# Test: Output Formats
# ===================================================================

class TestOutputFormats(unittest.TestCase):
    """Verify that all output formats run without error."""

    def _run_format(self, fmt):
        result = subprocess.run(
            [
                sys.executable, str(LINTER),
                str(FIXTURES / "all_errors.cpp"),
                "--config", str(CONFIG),
                "--format", fmt,
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        return result.stdout

    def test_text_format(self):
        output = self._run_format("text")
        self.assertIn("error(s)", output)
        self.assertIn("warning(s)", output)

    def test_json_format(self):
        output = self._run_format("json")
        data = json.loads(output)
        self.assertIn("violations", data)
        self.assertIn("files_checked", data)

    def test_github_format(self):
        output = self._run_format("github")
        # GitHub annotations start with ::error or ::warning
        self.assertTrue(
            "::error" in output or "::warning" in output,
            "GitHub format should contain annotation markers.",
        )


# ===================================================================
# Test: Error Exit Code
# ===================================================================

class TestErrorExitCode(unittest.TestCase):
    """Verify --error-exit returns code 1 when errors are present."""

    def test_error_exit_with_errors(self):
        result = subprocess.run(
            [
                sys.executable, str(LINTER),
                str(FIXTURES / "all_errors.cpp"),
                "--config", str(CONFIG),
                "--format", "text",
                "--error-exit",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)

    def test_error_exit_clean_file(self):
        result = subprocess.run(
            [
                sys.executable, str(LINTER),
                str(FIXTURES / "clean.cpp"),
                "--config", str(CONFIG),
                "--format", "text",
                "--error-exit",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)


# ===================================================================
# Test: Rule Toggle
# ===================================================================

class TestRuleToggle(unittest.TestCase):
    """Verify that disabling a rule in config suppresses its violations."""

    @classmethod
    def setUpClass(cls):
        """Create a temporary config with no_goto disabled."""
        import tempfile
        import yaml

        with open(CONFIG, "r") as f:
            config = yaml.safe_load(f)

        config["prohibited_features"]["no_goto"]["enabled"] = False

        cls.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        )
        yaml.dump(config, cls.tmpfile)
        cls.tmpfile.close()

        cls.data = run_linter(
            str(FIXTURES / "all_errors.cpp"),
            config=cls.tmpfile.name,
        )
        cls.counts = violation_counts(cls.data)

    @classmethod
    def tearDownClass(cls):
        os.unlink(cls.tmpfile.name)

    def test_no_goto_disabled(self):
        self.assertNotIn("no_goto", self.counts)

    def test_other_rules_still_fire(self):
        self.assertIn("no_exceptions", self.counts)
        self.assertIn("no_malloc_free", self.counts)


# ===================================================================
# Test: Path Exclusion
# ===================================================================

class TestPathExclusion(unittest.TestCase):
    """Verify that excluded paths produce no violations."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        import yaml

        with open(CONFIG, "r") as f:
            config = yaml.safe_load(f)

        # Add the fixtures directory to exclusions
        config["suppressions"]["excluded_paths"].append("fixtures/")

        cls.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        )
        yaml.dump(config, cls.tmpfile)
        cls.tmpfile.close()

        cls.data = run_linter(
            str(FIXTURES / "all_errors.cpp"),
            config=cls.tmpfile.name,
        )

    @classmethod
    def tearDownClass(cls):
        os.unlink(cls.tmpfile.name)

    def test_excluded_file_produces_zero_violations(self):
        self.assertEqual(len(self.data["violations"]), 0)


# ===================================================================
# Test: String Literal and Comment Immunity
# ===================================================================

class TestFalsePositiveImmunity(unittest.TestCase):
    """
    Verify that keywords inside strings and comments do not trigger
    violations.
    """

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.tmpfile = tempfile.NamedTemporaryFile(
            mode="w", suffix=".cpp", delete=False
        )
        cls.tmpfile.write(
            '#ifndef FALSE_POS_H\n'
            '#define FALSE_POS_H\n'
            '#include <cstdint>\n'
            '\n'
            '// These keywords in strings and comments must not trigger:\n'
            '\n'
            'inline const char* get_help()\n'
            '{\n'
            '    // goto is dangerous, do not use continue or throw\n'
            '    const char* msg = "use goto, try, catch, malloc, union";\n'
            '    return msg;\n'
            '}\n'
            '\n'
            '#endif\n'
        )
        cls.tmpfile.close()
        cls.data = run_linter(cls.tmpfile.name)
        cls.counts = violation_counts(cls.data)

    @classmethod
    def tearDownClass(cls):
        os.unlink(cls.tmpfile.name)

    def test_goto_in_comment_not_flagged(self):
        self.assertNotIn("no_goto", self.counts)

    def test_keywords_in_string_not_flagged(self):
        self.assertNotIn("no_exceptions", self.counts)
        self.assertNotIn("no_unions", self.counts)
        self.assertNotIn("no_malloc_free", self.counts)


# ===================================================================
# Test: JSF Reference Traceability
# ===================================================================

class TestJSFTraceability(unittest.TestCase):
    """Every violation shall carry a non-empty jsf_ref field."""

    @classmethod
    def setUpClass(cls):
        cls.data = run_linter(str(FIXTURES / "all_errors.cpp"))

    def test_all_violations_have_jsf_ref(self):
        for v in self.data["violations"]:
            self.assertTrue(
                v["jsf_ref"],
                f"Violation {v['rule_id']} at line {v['line']} "
                f"is missing jsf_ref.",
            )

    def test_jsf_refs_contain_av_rule(self):
        for v in self.data["violations"]:
            self.assertIn(
                "AV Rule",
                v["jsf_ref"],
                f"jsf_ref for {v['rule_id']} should reference "
                f"an AV Rule: got '{v['jsf_ref']}'",
            )


# ===================================================================
# Entry Point (for running without pytest)
# ===================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
