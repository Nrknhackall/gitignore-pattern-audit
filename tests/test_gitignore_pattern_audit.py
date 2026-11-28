import unittest

from gitignore_pattern_audit import evaluate


class GitignoreAuditTests(unittest.TestCase):
    def test_basename_matches_nested_paths(self):
        results, warnings = evaluate("*.log\n", [("debug.log", False), ("logs/app.log", False), ("logs/app.txt", False)])
        self.assertFalse(warnings)
        self.assertEqual([item[1] for item in results], [True, True, False])

    def test_last_matching_rule_wins(self):
        results, _ = evaluate("*.log\n!important.log\n", [("important.log", False), ("other.log", False)])
        self.assertEqual([item[1] for item in results], [False, True])

    def test_anchored_path(self):
        results, _ = evaluate("/build/output.bin\n", [("build/output.bin", False), ("src/build/output.bin", False)])
        self.assertEqual([item[1] for item in results], [True, False])

    def test_directory_only_rule(self):
        results, _ = evaluate("cache/\n", [("cache", True), ("cache", False), ("app/cache", True), ("app/cache/data.bin", False)])
        self.assertEqual([item[1] for item in results], [True, False, True, True])

    def test_escape_warning(self):
        _, warnings = evaluate("folder\\ name\n", [("folder name", False)])
        self.assertTrue(any("not supported" in item for item in warnings))


if __name__ == "__main__":
    unittest.main()
