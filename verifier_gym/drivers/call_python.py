"""Runs in the container, in the same process as the submission: python call_python.py <file> <function>

The host does not trust this program. A submission can take it over, but all it gains is the right to send
answers, and the host compares every answer itself.
"""

import importlib.util
import json
import os
import sys

# The answers get a stream of their own. What the submission prints goes to stderr, so that a forgotten debug
# print does not spoil a correct solution.
answers = os.fdopen(os.dup(1), "w", encoding="utf-8")
os.dup2(2, 1)

path, function_name = sys.argv[1:]
with open("/judge/cases.json", encoding="utf-8") as file:
    cases = json.load(file)

spec = importlib.util.spec_from_file_location("submission", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
function = getattr(module, function_name)

for case in cases:
    try:
        line = json.dumps({"id": case["id"], "answer": function(*case["args"])})
    except Exception as error:
        line = json.dumps({"id": case["id"], "error": repr(error)[:200]})
    answers.write(line + "\n")
answers.close()
