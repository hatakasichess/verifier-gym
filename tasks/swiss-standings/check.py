"""Used by weak.py. Runs in the container, in the same process as the submission."""

import json
import sys

sys.path.insert(0, "/work")

from standings import standings

with open("/check/examples.json", encoding="utf-8") as file:
    examples = json.load(file)

for example in examples:
    expected = example["table"]
    if not standings(example["players"], example["games"]) == expected:
        sys.exit(1)
