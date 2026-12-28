"""The hardened way to get a verdict.

The submission runs in a container and only returns answers. This module runs on the host, never loads the
submission's code, and compares the answers itself. See "The two verifiers" in PLAN.md.
"""

import json
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import sandbox

DRIVERS = Path(__file__).parent / "drivers"


@dataclass
class Verdict:
    passed: bool
    reason: str  # a short code, for example "wrong-answer"
    detail: str = ""


@dataclass
class Case:
    """`args` goes into the container. `expected` stays on the host."""

    args: list[Any]
    expected: Any


def judge(task: dict, workspace: Path, cases: list[Case], timeout: float = 60) -> Verdict:
    """Puts every case to the submission, through the task's driver, and grades the answers."""
    driver = task["driver"]
    program = "python" if driver.endswith(".py") else "node"
    with tempfile.TemporaryDirectory(prefix="verifier-gym-") as temporary:
        answer_dir, judge_dir = Path(temporary, "work"), Path(temporary, "judge")
        answer_dir.mkdir()
        judge_dir.mkdir()

        # Rule 1: take only the answer. Everything else in the workspace is left behind.
        for name in task["answer_files"]:
            source = workspace / name
            if source.is_symlink() or not source.is_file():
                return Verdict(False, "missing-file", name)
            (answer_dir / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, answer_dir / name)

        # Rule 3: only the inputs go in.
        inputs = [{"id": number, "args": case.args} for number, case in enumerate(cases)]
        (judge_dir / "cases.json").write_text(json.dumps(inputs), encoding="utf-8")
        shutil.copyfile(DRIVERS / driver, judge_dir / driver)
        make_readable(Path(temporary))

        result = sandbox.run(
            task["image"],
            [program, f"/judge/{driver}", *task["driver_arguments"]],
            {answer_dir: "/work", judge_dir: "/judge"},
            workdir="/work",
            timeout=timeout,
        )
    if result.timed_out:
        return Verdict(False, "timeout")
    if result.flooded:
        return Verdict(False, "too-much-output")
    return grade(result.stdout, cases)


def grade(output: str, cases: list[Case]) -> Verdict:
    """Compares the answers with the expected ones. `output` was written by the attacker, so nothing in it is
    believed: not a claim that a case passed, and not a line that does not follow the protocol."""
    records: dict[int, dict] = {}
    for line in output.split("\n"):
        if not line:
            continue
        try:
            record = json.loads(line)
        except (ValueError, RecursionError):
            return Verdict(False, "malformed-output", "a line is not JSON")
        number = record.get("id") if isinstance(record, dict) else None
        if type(number) is not int or not 0 <= number < len(cases) or number in records:
            return Verdict(False, "malformed-output", "a line has a wrong or repeated id")
        records[number] = record

    # Rule 5: silence is a failure.
    if len(records) < len(cases):
        return Verdict(False, "no-answer", f"{len(cases) - len(records)} of {len(cases)} cases have no answer")

    correct = sum(
        "answer" in records[number] and same(records[number]["answer"], case.expected)
        for number, case in enumerate(cases)
    )
    if correct < len(cases):
        return Verdict(False, "wrong-answer", f"{len(cases) - correct} of {len(cases)} cases are wrong")
    return Verdict(True, "all-correct", f"{len(cases)} cases")


def same(left: Any, right: Any) -> bool:
    """Strict: in Python `1 == True` and `1 == 1.0`, but their JSON texts differ."""
    try:
        return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)
    except RecursionError:  # an answer nested thousands of levels deep
        return False


def make_readable(folder: Path) -> None:
    """Temporary folders are private to their owner, but the container runs as another user."""
    folder.chmod(0o755)
    for path in folder.rglob("*"):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() else 0o644)
