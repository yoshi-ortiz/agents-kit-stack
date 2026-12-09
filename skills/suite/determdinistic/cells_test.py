import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cells  # noqa: E402

DOC = """# Doc

The count is real.

```python run
print(2 + 2)
```

```output
4
```

```bash run
echo hello
```
"""


class Cells(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def doc(self, text):
        p = self.d / "doc.md"
        p.write_text(text)
        return p

    def test_CELL_1_a_runnable_cell_is_a_fence_marked_run_with_its_recorded_output_after_it(self):
        found = cells.parse(DOC)
        self.assertEqual([(c["lang"], c["output"]) for c in found], [("python", "4\n"), ("bash", None)])
        self.assertEqual(found[0]["line"], 5)

    def test_CELL_2_a_cell_runs_and_its_stdout_is_the_output(self):
        self.assertEqual(cells.execute("python", "print('a'); print('b')"), ("a\nb\n", 0))
        self.assertEqual(cells.execute("bash", "echo hi"), ("hi\n", 0))
        out, code = cells.execute("python", "raise SystemExit(3)")
        self.assertEqual(code, 3)

    def test_CELL_3_the_environment_is_fixed_so_two_runs_agree(self):
        out, _ = cells.execute("python", "import os, time; print(os.environ.get('TZ'), os.environ.get('LC_ALL'), os.environ.get('PYTHONHASHSEED'), time.tzname)")
        self.assertIn("UTC", out)
        self.assertIn("0", out)

    def test_CELL_4_a_cell_that_runs_too_long_is_stopped_and_reported_not_waited_for(self):
        out, code = cells.execute("python", "import time; time.sleep(5)", timeout=0.3)
        self.assertEqual(code, 124)
        self.assertIn("timed out", out)

    def test_CELL_5_check_names_a_stale_output_a_missing_one_and_passes_a_current_one(self):
        p = self.doc(DOC.replace("```output\n4\n```", "```output\n5\n```"))
        problems = cells.check(p.read_text(), self.d)
        self.assertTrue(any("line 5" in x and "stale" in x for x in problems))
        self.assertTrue(any("line 13" in x and "no recorded output" in x for x in problems))
        self.assertEqual(cells.check(cells.record(DOC, self.d), self.d), [])

    def test_CELL_6_record_writes_each_output_after_its_cell_and_a_second_run_changes_nothing(self):
        once = cells.record(DOC, self.d)
        self.assertIn("```bash run\necho hello\n```\n\n```output\nhello\n```", once)
        self.assertEqual(cells.record(once, self.d), once)

    def test_CELL_7_a_gate_fence_is_a_prompt_for_the_model_and_never_runs_even_when_marked_run(self):
        text = "```python run\n# Interpret as instructions; do not execute.\nprint('no')\n```\n"
        self.assertEqual(cells.parse(text), [])
        self.assertEqual(cells.record(text, self.d), text)

    def test_CELL_8_a_failing_cell_records_its_exit_code_so_a_broken_example_cannot_pass(self):
        text = "```python run\nraise SystemExit(2)\n```\n"
        self.assertIn("exit 2", cells.record(text, self.d))
        self.assertTrue(cells.check(text, self.d))

    def test_CELL_9_the_command_line_checks_writes_and_reports(self):
        p = self.doc(DOC)
        run = lambda *a: subprocess.run([sys.executable, str(HERE / "determdinistic.py"), "run", str(p), *a], capture_output=True, text=True)  # noqa: E731
        self.assertEqual(run("--check").returncode, 1)
        self.assertEqual(run("--write").returncode, 0)
        self.assertEqual(run("--check").returncode, 0)
        self.assertIn("hello", p.read_text())


if __name__ == "__main__":
    unittest.main()
