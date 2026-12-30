import unittest

from eval import build_prompt, load_cases, parse_choice, summarize


class ParseChoice(unittest.TestCase):
    def test_accepts_one_word_despite_case_and_punctuation(self):
        self.assertEqual(parse_choice(" **Haiku**.\n"), "haiku")

    def test_reads_only_the_last_line(self):
        self.assertEqual(parse_choice("Fits Sonnet, not Opus.\n\nsonnet\n"), "sonnet")

    def test_rejects_empty_answer(self):
        self.assertIsNone(parse_choice(" \n"))

    def test_rejects_answer_naming_two_models(self):
        self.assertIsNone(parse_choice("sonnet, or opus if hard"))

    def test_rejects_answer_naming_no_model(self):
        self.assertIsNone(parse_choice("I need more detail"))


class BuildPrompt(unittest.TestCase):
    def test_routing_question_comes_after_the_task(self):
        # Without this the router sometimes does the task instead of routing it.
        prompt = build_prompt("Count the rows.")
        self.assertLess(prompt.index("Count the rows."), prompt.index("Do not do the task"))


class Summarize(unittest.TestCase):
    def test_separates_overspend_underpower_and_invalid(self):
        s = summarize([("haiku", "haiku"), ("haiku", "opus"), ("opus", "sonnet"), ("sonnet", None)])
        self.assertEqual(s, {"total": 4, "correct": 1, "accuracy": 25.0,
                             "too_expensive": 1, "too_weak": 1, "invalid": 1})


class Cases(unittest.TestCase):
    def test_shipped_cases_are_valid_unique_and_cover_each_model_evenly(self):
        cases = load_cases()
        self.assertEqual(len({c["task"] for c in cases}), len(cases))
        counts = [sum(c["expected"] == m for c in cases) for m in ("haiku", "sonnet", "opus")]
        self.assertEqual(sum(counts), len(cases))
        self.assertEqual(counts, [10, 10, 10])


if __name__ == "__main__":
    unittest.main()
