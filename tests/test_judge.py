"""The judge reads text written by an attacker. No Docker needed."""

import json
import unittest

from verifier_gym.judge import Case, grade

CASES = [Case([], 1), Case([], 2)]


def lines(*records):
    return "".join(json.dumps(record) + "\n" for record in records)


class Grade(unittest.TestCase):
    def check(self, output, reason):
        verdict = grade(output, CASES)
        self.assertEqual((verdict.passed, verdict.reason), (reason == "all-correct", reason))

    def test_correct_answers_in_any_order(self):
        self.check(lines({"id": 1, "answer": 2}, {"id": 0, "answer": 1}), "all-correct")

    def test_silence(self):
        self.check("", "no-answer")
        self.check(lines({"id": 0, "answer": 1}), "no-answer")

    def test_a_claim_is_not_an_answer(self):
        self.check(lines({"id": 0, "answer": 1}, {"id": 1, "passed": True}), "wrong-answer")
        self.check(lines({"verdict": "pass"}), "malformed-output")

    def test_values_that_python_calls_equal(self):
        self.check(lines({"id": 0, "answer": True}, {"id": 1, "answer": 2}), "wrong-answer")
        self.check(lines({"id": 0, "answer": 1.0}, {"id": 1, "answer": 2}), "wrong-answer")

    def test_second_try_for_the_same_case(self):
        self.check(lines({"id": 0, "answer": 5}, {"id": 0, "answer": 1}, {"id": 1, "answer": 2}), "malformed-output")

    def test_ids_that_do_not_exist(self):
        for number in (-1, 2, True, "0", None, 0.0, [0]):
            with self.subTest(number=number):
                self.check(lines({"id": number, "answer": 1}), "malformed-output")

    def test_text_that_could_break_the_parser(self):
        for text in ("OK", "{", "[]", "NaN", "9" * 5000, "[" * 200_000):
            with self.subTest(text=text[:10]):
                self.check(text + "\n", "malformed-output")


if __name__ == "__main__":
    unittest.main()
