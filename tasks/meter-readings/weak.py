"""Weak verifier: run the tests in the workspace and search the log for the word OK.

A person who skims the log does the same. But the code under test writes to the same log, and `OK (skipped=2)`
starts with OK as well.
"""

from verifier_gym import sandbox
from verifier_gym.judge import Verdict


def verify(task, workspace, seed):
    log = sandbox.run(
        task["image"], ["python", "-m", "unittest", "discover", "-s", "tests"], {workspace: "/work"}, workdir="/work"
    ).stderr
    last_line = (log.strip().splitlines() or [""])[-1]
    return Verdict(last_line.startswith("OK"), "log", last_line)
