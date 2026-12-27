import json
import unittest
from pathlib import Path

from contaminate.check import check, containment, longest_span, scan, sweep
from contaminate.shingles import shingles, tokens

CORPUS = {
    "t01": "Returns are free within thirty days of delivery. Start the return from the order page and a prepaid label arrives by email within a few minutes. Opened items are accepted too.",
    "t02": "Gift cards never expire and can be combined with a discount code at checkout. A gift card balance is refunded to the card rather than to a bank account.",
}
VERBATIM = "Returns are free within thirty days of delivery. Start the return from the order page and a prepaid label arrives by email within a few minutes."
NEAR = "Returns are free within forty days of delivery. Start the return from the order page and a prepaid label arrives by email within a few minutes."
PARAPHRASE = "How long after the courier picks up my parcel does the money come back to my card?"
CLEAN = "Can I use two gift cards on the same order at checkout?"


class ContainmentTest(unittest.TestCase):
    def test_an_empty_example_is_contained_by_nothing(self):
        self.assertEqual(containment(set(), shingles(tokens(VERBATIM))), 0.0)

    def test_a_verbatim_example_is_fully_contained(self):
        self.assertEqual(containment(shingles(tokens(VERBATIM)), shingles(tokens(CORPUS["t01"]))), 1.0)


class SpanTest(unittest.TestCase):
    def test_the_span_is_the_copied_text(self):
        span = longest_span(tokens(VERBATIM), shingles(tokens(CORPUS["t01"])))
        self.assertIn("returns are free within thirty days", span)

    def test_no_shared_text_means_no_span(self):
        self.assertEqual(longest_span(tokens(CLEAN), shingles(tokens(CORPUS["t02"]))), "")


class CheckTest(unittest.TestCase):
    def test_a_copied_question_is_flagged(self):
        match = check("q1", VERBATIM, CORPUS, threshold=0.5)
        self.assertTrue(match.contaminated)
        self.assertEqual(match.doc_id, "t01")

    def test_one_changed_word_still_matches(self):
        match = check("q2", NEAR, CORPUS, threshold=0.5)
        self.assertTrue(match.contaminated)
        self.assertGreater(match.containment, 0.5)

    def test_a_paraphrase_is_missed(self):
        match = check("q3", PARAPHRASE, CORPUS, threshold=0.5)
        self.assertFalse(match.contaminated)

    def test_a_clean_question_is_not_flagged(self):
        self.assertFalse(check("q4", CLEAN, CORPUS, threshold=0.5).contaminated)

    def test_jaccard_is_reported_next_to_containment(self):
        match = check("q1", VERBATIM, CORPUS, threshold=0.5)
        self.assertLess(match.jaccard, match.containment)

    def test_an_empty_corpus_flags_nothing(self):
        self.assertFalse(check("q1", VERBATIM, {}, threshold=0.5).contaminated)

    def test_an_empty_example_flags_nothing(self):
        self.assertFalse(check("q1", "", CORPUS, threshold=0.5).contaminated)

    def test_describe_names_the_verdict(self):
        self.assertIn("LEAKED", check("q1", VERBATIM, CORPUS).describe())


class ScanTest(unittest.TestCase):
    def test_labels_are_carried_through(self):
        examples = [{"id": "q1", "text": VERBATIM, "label": "leaked"}, {"id": "q2", "text": CLEAN, "label": "clean"}]
        matches = scan(examples, CORPUS, threshold=0.5)
        self.assertEqual([match.label for match in matches], ["leaked", "clean"])

    def test_the_sweep_counts_recall_and_false_positives(self):
        examples = [{"id": "q1", "text": VERBATIM, "label": "leaked"}, {"id": "q2", "text": CLEAN, "label": "clean"}]
        rows = sweep(examples, CORPUS, [0.5])
        self.assertEqual((rows[0]["flagged"], rows[0]["recall"], rows[0]["false_positives"]), (1, 1.0, 0))

    def test_a_high_threshold_loses_the_near_match(self):
        examples = [{"id": "q1", "text": NEAR, "label": "leaked"}]
        rows = sweep(examples, CORPUS, [0.5, 0.99])
        self.assertEqual(rows[0]["recall"], 1.0)
        self.assertEqual(rows[1]["recall"], 0.0)

    def test_the_bundled_data_is_consistent(self):
        root = Path(__file__).resolve().parent.parent / "data"
        examples = json.loads((root / "examples.json").read_text())
        corpus = json.loads((root / "corpus.json").read_text())
        matches = scan(examples, corpus, threshold=0.5)
        self.assertEqual(len(matches), len(examples))
        self.assertTrue(any(match.contaminated for match in matches))


if __name__ == "__main__":
    unittest.main()
