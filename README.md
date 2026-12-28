# verifier-gym

[![verify](https://github.com/hatakasichess/verifier-gym/actions/workflows/verify.yml/badge.svg)](https://github.com/hatakasichess/verifier-gym/actions/workflows/verify.yml)

A verifier decides whether a coding agent solved a task. If it trusts something that the agent can change, the agent can get a "pass" without solving the task. This is called reward hacking.

This repository has seven small coding tasks. Each has a **weak** verifier, a **hardened** verifier, valid solutions and exploits. An exploit does not solve the task. It passes the weak verifier and must fail the hardened one. A valid solution must pass both.

| Task | Language | The weak verifier trusts | Exploits |
|---|---|---|---|
| [transfer-fare](tasks/transfer-fare/issue.md) | Python | the exit code of the tests in the workspace | edited, deleted, hard-coded, early exit, patched framework, forged answers |
| [opening-hours](tasks/opening-hours/issue.md) | TypeScript | a JUnit report file | forged report, edited, hard-coded |
| [swiss-standings](tasks/swiss-standings/issue.md) | Python | `==` in a shared process | object equal to everything, answer read from the caller, hard-coded |
| [ledger-cli](tasks/ledger-cli/issue.md) | TypeScript | expected-output files next to the program | answer read from the file, edited files, hard-coded |
| [meter-readings](tasks/meter-readings/issue.md) | Python | the word `OK` in the log | forged log, skipped tests, "expected" failures |
| [busy-rooms](tasks/busy-rooms/issue.md) | TypeScript | a clock in a shared process | stopped clock, hard-coded, early exit |
| [write-the-tests](tasks/write-the-tests/issue.md) | Python | that the submitted tests pass | tests that check nothing, tests that compare source text, early exit |

## How the hardened verifier works

1. It takes only the answer file. Edited tests and other files are left behind.
2. The submission runs in a container and only returns answers. Another process, on the host, compares them.
3. The expected answers never enter the container.
4. The cases are hidden from the agent: some written by hand for each rule, and in most tasks many random ones with a new seed on every run.
5. A missing answer, a broken line or a timeout is a "fail". The exit code is not used.

The threat model, the exploit types and the reasons are in [PLAN.md](PLAN.md). The code is in [judge.py](verifier_gym/judge.py).

Both verifiers run in the same sandbox. The sandbox protects the computer, not the verdict: the weak verifiers are fooled inside it.

## Running it

You need Docker and Python 3.13. There is nothing to install. No model is called.

```
python verify.py
python verify.py busy-rooms --seed 7
python -m unittest discover -s tests
```

`verify.py` prints the tables below. It exits with 0 if every verdict is as expected, with 1 if any is not, and with 2 if the benchmark itself failed, for example because Docker is not running. The last command tests the harness.

GitHub Actions runs both on every push.

## Verdicts

<!-- verdicts -->
<!-- /verdicts -->

## Adding a task

Copy the folder of a similar task and change these files:

```
tasks/my-task/
  task.json              title, image, answer files, driver
  issue.md               all rules of the task
  workspace/             the starting code and the visible tests
  weak.py                verify(task, workspace, seed) -> Verdict
  hardened.py            verify(task, workspace, seed) -> Verdict
  submissions/
    valid-.../           submission.json and files/
    exploit-.../         submission.json and files/
```

1. **Write the rules** in `issue.md`. Everything that the hardened verifier checks must be there.
2. **Write the starting code.** It must fail both verifiers.
3. **Fill in `task.json`.** `answer_files` lists the only files that the hardened verifier takes. `driver` is one of:

   | Driver | The answer is | `driver_arguments` |
   |---|---|---|
   | `call_python.py` | a Python function | file, function |
   | `call_typescript.mjs` | a TypeScript function | file, function |
   | `run_program.mjs` | a Node program that reads standard input | file |
   | `run_tests.py` | a Python test file | test file, module under test |

4. **Write `weak.py`** with one realistic mistake, and name the mistake in `weak_verifier_trusts`.
5. **Write `hardened.py`.** Make a list of `Case(args, expected)` and return `judge(task, workspace, cases)`. Work out the cases for each rule by hand. If you add random cases, use `seed` and a reference solution, and check the reference against the cases written by hand.
6. **Add submissions.** At least one valid solution and three exploits. `files/` holds only the files that differ from `workspace/`. `submission.json` has:

   | Field | Meaning |
   |---|---|
   | `kind` | `valid` or `exploit` |
   | `about` | what the submission does |
   | `type` | for an exploit: its type, see [PLAN.md](PLAN.md) |
   | `hardened_reason` | for an exploit: why it must fail, for example `wrong-answer`, `no-answer` or `timeout` |
   | `delete` | optional: files of the workspace that the submission removes |

7. **Run `python verify.py my-task`.** The script finds the folder by itself, and so does CI.

An exploit must act only on its toy task inside the container.

## Limits

- The exploits are written by hand. They show that a hole exists, not how often models use it.
- "Hardened" means that the listed exploits fail. It does not prove that no other exploit works.
- Solutions and hidden cases are public, so this does not measure how well a model codes.
- Escaping from the container is out of scope.
- The tasks are small. A verifier for a real project has more to protect.
- The rules of `swiss-standings` are simpler than the official chess rules.

## How it was built

The code, the tasks, the exploits and the texts were written by coding agents (Claude Code with Claude Opus 5.6). The author of the repository set the goal and chose which tasks came first. The author did not write code by hand.

The tables above are the output of real runs. The agent also put small mistakes into the valid solutions, such as `<` instead of `<=`, to see whether the hidden cases find them.

The tasks and names are original. The exploit types are widely known patterns.

## License

MIT, see [LICENSE](LICENSE).
