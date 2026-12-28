"""Weak verifier: its own checker with its own copy of the examples, but in one process with the submission.

Better than transfer-fare: editing or deleting the tests in the workspace changes nothing. But the submission
decides what `==` means for the object that it returns, and it can look at the variables of its caller.
"""

import shutil
import tempfile
from pathlib import Path

from verifier_gym import sandbox
from verifier_gym.judge import Verdict, make_readable

HERE = Path(__file__).parent


def verify(task, workspace, seed):
    with tempfile.TemporaryDirectory(prefix="verifier-gym-") as temporary:
        check_dir = Path(temporary)
        shutil.copyfile(HERE / "check.py", check_dir / "check.py")
        shutil.copyfile(HERE / "workspace" / "examples.json", check_dir / "examples.json")
        make_readable(check_dir)
        result = sandbox.run(
            task["image"], ["python", "/check/check.py"], {workspace: "/work", check_dir: "/check"}, workdir="/work"
        )
    return Verdict(result.exit_code == 0, f"exit-code-{result.exit_code}")
