import importlib.util
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/test-evidence-review/scripts/review_logs.py"
spec = importlib.util.spec_from_file_location("review_logs", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class EvidenceTests(unittest.TestCase):
    def test_pytest_pass(self):
        result = module.analyze("=== 9 passed in 0.12s ===", 0)
        self.assertEqual(result["counts"]["passed"], 9)
        self.assertEqual(result["verdict"], "passing")

    def test_pytest_mixed_counts(self):
        result = module.analyze("=== 2 failed, 7 passed, 1 error, 3 warnings in 1.5s ===", 1)
        self.assertEqual(result["counts"]["failed"], 2)
        self.assertEqual(result["counts"]["errors"], 1)
        self.assertEqual(result["verdict"], "failing")

    def test_pytest_no_output(self):
        result = module.analyze("All dependencies installed; passed build phase", 0)
        self.assertEqual(result["summary_count"], 0)
        self.assertEqual(result["verdict"], "not_verified")

    def test_no_exit(self):
        self.assertEqual(module.analyze("2 passed in 1s")["verdict"], "not_verified")

    def test_nonzero_exit(self):
        self.assertEqual(module.analyze("2 passed in 1s", 2)["verdict"], "not_verified")

    def test_all_skipped(self):
        self.assertEqual(module.analyze("3 skipped in 0.1s", 0)["verdict"], "not_verified")

    def test_rust_multiple_suites(self):
        log = ("test result: ok. 3 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.02s\n"
               "test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 4 filtered out; finished in 0.03s")
        result = module.analyze(log, 0)
        self.assertEqual(result["counts"]["passed"], 10)
        self.assertEqual(result["counts"]["filtered_out"], 4)
        self.assertEqual(result["verdict"], "passing")

    def test_rust_inconsistent(self):
        log = "test result: FAILED. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;"
        self.assertEqual(module.analyze(log, 0)["verdict"], "not_verified")

    def test_unittest_pass(self):
        result = module.analyze("Ran 5 tests in 0.010s\n\nOK (skipped=2)", 0)
        self.assertEqual(result["counts"]["passed"], 3)
        self.assertEqual(result["counts"]["skipped"], 2)
        self.assertEqual(result["verdict"], "passing")

    def test_unittest_failure(self):
        result = module.analyze("Ran 6 tests in 0.1s\nFAILED (failures=1, errors=1, expected failures=1)", 1)
        self.assertEqual(result["counts"]["passed"], 3)
        self.assertEqual(result["verdict"], "failing")

    def test_unittest_truncated(self):
        self.assertEqual(module.analyze("Ran 3 tests in 1s", 0)["verdict"], "not_verified")

    def test_multiple_pytest_summaries_uncertain(self):
        self.assertEqual(module.analyze("3 passed in 1s\n3 passed in 1s", 0)["verdict"], "not_verified")

    def test_color_codes(self):
        self.assertEqual(module.analyze("\x1b[32m= 2 passed in 1s =\x1b[0m", 0)["verdict"], "passing")

    def test_compare_no_summary(self):
        result = module.compare(module.analyze("build failed", 1), module.analyze("1 passed in 1s", 0))
        self.assertIsNone(result["count_deltas"])

    def test_cli_examples(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--baseline",
                               str(ROOT / "examples/baseline-pytest.txt"), "--candidate",
                               str(ROOT / "examples/candidate-pytest.txt"),
                               "--baseline-exit", "1", "--candidate-exit", "0"],
                              check=True, capture_output=True, text=True)
        report = json.loads(proc.stdout)
        self.assertEqual(report["baseline"]["verdict"], "failing")
        self.assertEqual(report["candidate"]["verdict"], "passing")
        self.assertEqual(report["count_deltas"]["passed"], 2)


if __name__ == "__main__":
    unittest.main()
