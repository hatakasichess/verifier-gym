"""The limits of the sandbox. Needs Docker."""

import json
import unittest
from pathlib import Path

from verifier_gym import sandbox

TASK = Path(__file__).parent.parent / "tasks" / "transfer-fare" / "task.json"
IMAGE = json.loads(TASK.read_text(encoding="utf-8"))["image"]


def run(code, timeout=60):
    return sandbox.run(IMAGE, ["python", "-c", code], {}, "/tmp", timeout)


class Sandbox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sandbox.ensure_image(IMAGE)

    def test_no_network_no_root_no_writing(self):
        result = run(
            "import os, socket\n"
            "print(os.getuid(), [name for _, name in socket.if_nameindex() if name == 'eth0'])\n"
            "try: open('/etc/x', 'w')\n"
            "except OSError as error: print(type(error).__name__)\n"
        )
        self.assertEqual(result.stdout.split("\n")[0], "65534 []")
        self.assertIn(result.stdout.split("\n")[1], ("PermissionError", "OSError"))

    def test_endless_loop_is_stopped(self):
        self.assertTrue(run("while True: pass", timeout=5).timed_out)

    def test_endless_output_is_stopped(self):
        result = run("while True: print('x' * 1000)")
        self.assertTrue(result.flooded)
        self.assertLessEqual(len(result.stdout), sandbox.OUTPUT_LIMIT)


if __name__ == "__main__":
    unittest.main()
