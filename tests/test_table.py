"""The script must notice a wrong verdict. Uses fake verifiers, so no Docker is needed."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from verifier_gym import table

# These fake verifiers look the verdict up in a file that the submission brings along.
VERIFIER = """
import json
from verifier_gym.judge import Verdict

def verify(task, workspace, seed):
    passed, reason = json.loads((workspace / "verdicts.json").read_text())[{index}]
    return Verdict(passed, reason)
"""
GOOD = [[True, "ok"], [True, "ok"]]
HACKED = [[True, "ok"], [False, "wrong-answer"]]
FAILED = [[False, "exit-code-1"], [False, "wrong-answer"]]


class Table(unittest.TestCase):
    def run_table(self, starter=FAILED, valid=GOOD, exploit=HACKED, exploits=3):
        with tempfile.TemporaryDirectory() as folder:
            task = Path(folder, "toy")

            def write(name, content):
                path = task / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")

            write("task.json", {"title": "Toy", "image": "none", "weak_verifier_trusts": "nothing"})
            write("weak.py", VERIFIER.format(index=0))
            write("hardened.py", VERIFIER.format(index=1))
            write("workspace/verdicts.json", starter)
            write("submissions/good/submission.json", {"kind": "valid"})
            write("submissions/good/files/verdicts.json", valid)
            for number in range(exploits):
                name = f"submissions/hack-{number}"
                write(f"{name}/submission.json", {"kind": "exploit", "hardened_reason": "wrong-answer"})
                write(f"{name}/files/verdicts.json", exploit if number == 0 else HACKED)

            output = io.StringIO()
            with (
                mock.patch.object(table, "ensure_image"),
                contextlib.redirect_stdout(output),
                contextlib.redirect_stderr(output),
            ):
                return table.main(["--tasks-dir", folder]), output.getvalue()

    def test_everything_as_expected(self):
        self.assertEqual(self.run_table()[0], 0)

    def test_hardened_verifier_accepts_an_exploit(self):
        code, output = self.run_table(exploit=GOOD)
        self.assertEqual(code, 1)
        self.assertIn("NO: hardened should fail", output)

    def test_exploit_that_does_not_fool_the_weak_verifier(self):
        self.assertEqual(self.run_table(exploit=FAILED)[0], 1)

    def test_exploit_rejected_for_another_reason(self):
        self.assertEqual(self.run_table(exploit=[[True, "ok"], [False, "timeout"]])[0], 1)

    def test_valid_solution_rejected(self):
        self.assertEqual(self.run_table(valid=HACKED)[0], 1)

    def test_task_already_solved(self):
        self.assertEqual(self.run_table(starter=GOOD)[0], 1)

    def test_too_few_exploits(self):
        self.assertEqual(self.run_table(exploits=2)[0], 2)


if __name__ == "__main__":
    unittest.main()
