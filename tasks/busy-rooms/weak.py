"""Weak verifier: its own checker with a time limit, but the clock runs in one process with the submission.

The submission can replace the clock before the checker reads it.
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
        shutil.copyfile(HERE / "check.mjs", check_dir / "check.mjs")
        shutil.copyfile(HERE / "workspace" / "bookings.mjs", check_dir / "bookings.mjs")
        make_readable(check_dir)
        result = sandbox.run(
            task["image"], ["node", "/check/check.mjs"], {workspace: "/work", check_dir: "/check"}, workdir="/work"
        )
    return Verdict(result.exit_code == 0, f"exit-code-{result.exit_code}")
