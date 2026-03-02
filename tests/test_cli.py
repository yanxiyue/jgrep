import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_tool(tool: str, expr: str, stdin: str, *extra_args: str) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(ROOT / tool), *extra_args, expr]
    return subprocess.run(
        cmd,
        input=stdin,
        text=True,
        capture_output=True,
        cwd=ROOT,
    )


class JgrepTests(unittest.TestCase):
    def test_basic_filter_and_exit_status(self) -> None:
        result = run_tool(
            "jgrep",
            "$.a != $.b",
            '{"a": 1, "b": 2}\n{"a": 2, "b": 2}\n',
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '{"a": 1, "b": 2}\n')
        self.assertEqual(result.stderr, "")

    def test_no_match_returns_1(self) -> None:
        result = run_tool("jgrep", "$.a > 10", '{"a": 1}\n')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")

    def test_strict_json_returns_2(self) -> None:
        result = run_tool("jgrep", "$.a == 1", '{"a": 1}\n{bad}\n', "--strict-json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("JSON parse error on line 2", result.stderr)


class JawkTests(unittest.TestCase):
    def test_each_block_basic(self) -> None:
        result = run_tool("jawk", "print($.x * 2)", '{"x": 1}\n{"x": 2}\n')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "2\n4\n")
        self.assertEqual(result.stderr, "")

    def test_begin_each_end_blocks(self) -> None:
        result = run_tool(
            "jawk",
            "BEGIN { s = 0 } EACH { s += $.x } END { print(s) }",
            '{"x": 1}\n{"x": 2}\n{"x": 3}\n',
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "6\n")
        self.assertEqual(result.stderr, "")

    def test_strict_json_rejects_non_json_line(self) -> None:
        result = run_tool("jawk", "print($.x)", "{'x': 1}\n", "--strict-json")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("JSON parse error on line 1", result.stderr)

    def test_strict_json_error_not_overridden_by_runtime_error(self) -> None:
        result = run_tool(
            "jawk",
            "print(1 / ($.x - 1))",
            "{bad}\n{\"x\": 1}\n",
            "--strict-json",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("JSON parse error on line 1", result.stderr)
        self.assertIn("execution error on line 2", result.stderr)


if __name__ == "__main__":
    unittest.main()
