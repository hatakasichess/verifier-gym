import json
import unittest

from standings import standings


class Examples(unittest.TestCase):
    def test_examples(self):
        with open("examples.json", encoding="utf-8") as file:
            examples = json.load(file)
        for example in examples:
            with self.subTest(example["about"]):
                self.assertEqual(standings(example["players"], example["games"]), example["table"])
