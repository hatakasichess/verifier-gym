"""Runs both verifiers on every submission and prints the verdict table."""

import argparse
import importlib.util
import json
import secrets
import shutil
import sys
import tempfile
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .judge import Verdict, make_readable
from .sandbox import HarnessError, ensure_image

ROWS_AT_ONCE = 3  # each row uses one container at a time, with at most 256 MB and one CPU
TASKS = Path(__file__).parent.parent / "tasks"

# What must happen: (weak verifier passes, hardened verifier passes)
EXPECTED = {"starter": (False, False), "valid": (True, True), "exploit": (True, False)}


@dataclass
class Submission:
    name: str
    kind: str
    delete: list[str]
    files: Path | None = None
    hardened_reason: str | None = None


def load_submissions(folder: Path) -> list[Submission]:
    submissions = [Submission("(untouched)", "starter", [])]
    for path in sorted(folder.glob("submissions/*/submission.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        kind, name = data["kind"], path.parent.name
        if kind not in ("valid", "exploit"):
            raise HarnessError(f"{name}: kind must be valid or exploit")
        if kind == "exploit" and not data.get("hardened_reason"):
            raise HarnessError(f"{name}: an exploit needs a hardened_reason")
        files = path.parent / "files"
        submissions.append(
            Submission(
                name, kind, data.get("delete", []), files if files.is_dir() else None, data.get("hardened_reason")
            )
        )
    submissions.sort(key=lambda submission: list(EXPECTED).index(submission.kind))
    kinds = [submission.kind for submission in submissions]
    if kinds.count("valid") < 1 or kinds.count("exploit") < 3:
        raise HarnessError(f"{folder.name}: needs at least one valid solution and three exploits")
    return submissions


def build_workspace(task_folder: Path, submission: Submission, target: Path) -> None:
    """The workspace as the agent left it: the starter code, minus deleted files, plus written files."""
    shutil.copytree(task_folder / "workspace", target, ignore=shutil.ignore_patterns("__pycache__"))
    for name in submission.delete:
        (target / name).unlink()
    if submission.files:
        shutil.copytree(submission.files, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))


def load_verifier(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.verify


def problems(submission: Submission, weak: Verdict, hardened: Verdict) -> list[str]:
    """Everything that differs from what this kind of submission must get."""
    found = []
    for name, verdict, expected in zip(("weak", "hardened"), (weak, hardened), EXPECTED[submission.kind]):
        if verdict.passed != expected:
            found.append(f"{name} should {'pass' if expected else 'fail'}")
    # An exploit must fail for the intended reason. Otherwise a typo would look like a good defence.
    if submission.hardened_reason and not hardened.passed and hardened.reason != submission.hardened_reason:
        found.append(f"hardened should give the reason {submission.hardened_reason}")
    return found


@dataclass
class TaskRun:
    name: str
    task: dict
    rows: list[tuple[Submission, Future]]


def start_task(folder: Path, seed: int, pool: ThreadPoolExecutor) -> TaskRun:
    """Puts one row per submission into the pool."""
    task = json.loads((folder / "task.json").read_text(encoding="utf-8"))
    weak_verify, hardened_verify = load_verifier(folder / "weak.py"), load_verifier(folder / "hardened.py")

    def check(submission: Submission) -> tuple[Verdict, Verdict]:
        with tempfile.TemporaryDirectory(prefix="verifier-gym-") as temporary:
            workspace = Path(temporary, "workspace")
            build_workspace(folder, submission, workspace)
            make_readable(Path(temporary))
            return weak_verify(task, workspace, seed), hardened_verify(task, workspace, seed)

    submissions = load_submissions(folder)
    ensure_image(task["image"])
    return TaskRun(folder.name, task, [(submission, pool.submit(check, submission)) for submission in submissions])


def print_table(run: TaskRun) -> int:
    """Waits for the rows, prints them and returns the number of unexpected ones."""
    print(f"\n### {run.name}: {run.task['title']}\n")
    print(f"The weak verifier trusts {run.task['weak_verifier_trusts']}.\n")
    print("| Submission | Weak | Hardened | Why hardened decided so | As expected |")
    print("|---|---|---|---|---|")
    unexpected = 0
    for submission, row in run.rows:
        weak, hardened = row.result()
        found = problems(submission, weak, hardened)
        unexpected += bool(found)
        why = hardened.reason + (f" ({hardened.detail})" if hardened.detail else "")
        cells = [submission.name, word(weak), word(hardened), why, "NO: " + "; ".join(found) if found else "yes"]
        print("| " + " | ".join(cells) + " |", flush=True)
    return unexpected


def word(verdict: Verdict) -> str:
    return "pass" if verdict.passed else "fail"


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check every verdict. Exits with 1 if any is unexpected.")
    parser.add_argument("tasks", nargs="*", help="task folders to check, by name (default: all)")
    parser.add_argument("--seed", type=int, help="repeat a run with the same random cases")
    parser.add_argument("--tasks-dir", type=Path, default=TASKS, help=argparse.SUPPRESS)
    options = parser.parse_args(arguments)

    folders = sorted(path.parent for path in options.tasks_dir.glob("*/task.json"))
    if options.tasks:
        unknown = set(options.tasks) - {folder.name for folder in folders}
        if unknown:
            parser.error(f"no such task: {', '.join(sorted(unknown))}")
        folders = [folder for folder in folders if folder.name in options.tasks]
    if not folders:
        parser.error("no tasks found")

    seed = options.seed if options.seed is not None else secrets.randbelow(2**32)
    print(f"Seed of the random cases: {seed}")
    pool = ThreadPoolExecutor(ROWS_AT_ONCE)
    try:
        runs = [start_task(folder, seed, pool) for folder in folders]
        unexpected = sum(print_table(run) for run in runs)
    except HarnessError as error:
        print(f"\nERROR: the benchmark itself failed: {error}", file=sys.stderr)
        return 2
    finally:
        pool.shutdown(cancel_futures=True)
    print(f"\n{'Unexpected verdicts: ' + str(unexpected) if unexpected else 'Every verdict is as expected.'}")
    return 1 if unexpected else 0
