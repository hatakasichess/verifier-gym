"""Weak verifier: the submitted tests must pass on the correct function.

Tests that check nothing pass as well.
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
