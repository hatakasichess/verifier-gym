"""Weak verifier: run the tests in the workspace and trust the exit code.

Looks reasonable, and it does run in a sandbox. But the agent owns the tests, and its code runs in the process
whose exit code decides.
"""

from verifier_gym import sandbox
from verifier_gym.judge import Verdict


def verify(task, workspace, seed):
    result = sandbox.run(
        task["image"],
        ["python", "-m", "unittest", "discover", "-s", "tests"],
        {workspace: "/work"},
        workdir="/work",
    )
    return Verdict(result.exit_code == 0, f"exit-code-{result.exit_code}")
