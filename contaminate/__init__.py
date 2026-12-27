"""Check whether an eval set has leaked into a training corpus."""

from .check import Match, check, scan
from .minhash import candidates, estimated_jaccard, signature
from .shingles import jaccard, shingles, tokens

__all__ = [
    "Match",
    "candidates",
    "check",
    "estimated_jaccard",
    "jaccard",
    "scan",
    "shingles",
    "signature",
    "tokens",
]
