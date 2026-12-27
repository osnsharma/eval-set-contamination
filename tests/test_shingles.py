import unittest

from contaminate.minhash import candidates, estimated_jaccard, signature
from contaminate.shingles import jaccard, shingles, tokens


class TokensTest(unittest.TestCase):
    def test_case_is_folded_and_punctuation_dropped(self):
        self.assertEqual(tokens("Returns, free!"), ["returns", "free"])

    def test_numbers_are_tokens(self):
        self.assertEqual(tokens("30 days"), ["30", "days"])


class ShingleTest(unittest.TestCase):
    def test_a_long_text_has_len_minus_n_plus_one_shingles(self):
        self.assertEqual(len(shingles([str(i) for i in range(20)], 13)), 8)

    def test_a_short_text_has_one_shingle(self):
        self.assertEqual(len(shingles(["a", "b"], 13)), 1)

    def test_an_empty_text_has_none(self):
        self.assertEqual(shingles([], 13), set())

    def test_identical_texts_share_every_shingle(self):
        words = "one two three four five six seven eight nine ten eleven twelve thirteen".split()
        self.assertEqual(jaccard(shingles(words), shingles(words)), 1.0)

    def test_unrelated_texts_share_none(self):
        left = "one two three four five six seven eight nine ten eleven twelve thirteen".split()
        right = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu".split()
        self.assertEqual(jaccard(shingles(left), shingles(right)), 0.0)

    def test_a_bad_n_is_refused(self):
        with self.assertRaises(ValueError):
            shingles(["a"], 0)


class MinHashTest(unittest.TestCase):
    def setUp(self):
        self.words = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split()

    def test_a_signature_is_deterministic(self):
        value = shingles(self.words)
        self.assertEqual(signature(value), signature(value))

    def test_a_signature_has_the_requested_length(self):
        self.assertEqual(len(signature(shingles(self.words), permutations=32)), 32)

    def test_an_identical_set_estimates_one(self):
        value = signature(shingles(self.words))
        self.assertEqual(estimated_jaccard(value, value), 1.0)

    def test_the_estimate_is_near_the_truth_for_a_partial_overlap(self):
        left = shingles(self.words)
        right = shingles(self.words[5:] + "fifteen sixteen seventeen eighteen nineteen twenty twentyone twentytwo twentythree".split())
        truth = jaccard(left, right)
        estimate = estimated_jaccard(signature(left, 128), signature(right, 128))
        self.assertLess(abs(estimate - truth), 0.25)

    def test_mismatched_signature_lengths_are_refused(self):
        with self.assertRaises(ValueError):
            estimated_jaccard((1, 2), (1,))

    def test_candidates_find_two_similar_texts(self):
        near = signature(shingles(self.words))
        far = signature(shingles("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu".split()))
        pairs = candidates({"near": near, "copy": near, "far": far}, bands=8)
        self.assertIn(("copy", "near"), pairs)

    def test_candidates_reject_a_bad_band_count(self):
        with self.assertRaises(ValueError):
            candidates({"a": tuple(range(10))}, bands=3)


if __name__ == "__main__":
    unittest.main()
