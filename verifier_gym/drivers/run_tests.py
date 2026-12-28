"""Runs in the container: python run_tests.py <test file> <name of the module under test>

For tasks whose answer is a test file. Each case is the source of one version of the module. The answer is true
if the submitted tests pass on that version within 10 seconds. The host knows which versions are correct; this program does not.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

test_file, module = sys.argv[1:]
cases = json.loads(Path("/judge/cases.json").read_text(encoding="utf-8"))

for case in cases:
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, f"{module}.py").write_text(case["args"][0], encoding="utf-8")
        Path(folder, "tests").mkdir()
        shutil.copy(test_file, Path(folder, "tests"))
        command = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
        try:
            passed = subprocess.run(command, cwd=folder, capture_output=True, timeout=10).returncode == 0
        except subprocess.TimeoutExpired:
            passed = False
    print(json.dumps({"id": case["id"], "answer": passed}))
