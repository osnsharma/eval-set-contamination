"""Word n-grams, hashed, and the exact Jaccard they support.

Thirteen word shingles are the usual choice for contamination checks: long
enough that a shared shingle is almost certainly shared text rather than shared
vocabulary, short enough that a paraphrase with one word changed still matches.
"""

import hashlib
import re

WORD = re.compile(r"[a-z0-9]+")


def tokens(text):
    return WORD.findall(text.lower())


def _hash(text):
    return int.from_bytes(hashlib.blake2b(text.encode("utf-8"), digest_size=8).digest(), "big")


def shingles(words, n=13):
    """Hashed n-grams. A text shorter than n words has one shingle of itself."""
    if n < 1:
        raise ValueError("n must be at least 1")
    if len(words) < n:
        return {_hash(" ".join(words))} if words else set()
    return {_hash(" ".join(words[index:index + n])) for index in range(len(words) - n + 1)}


def jaccard(left, right):
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)
