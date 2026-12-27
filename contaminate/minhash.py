"""MinHash signatures, so a big corpus does not need every pair compared.

A signature estimates Jaccard from 64 numbers instead of a whole shingle set,
and bands of it produce candidate pairs: two texts that agree on any band are
worth an exact comparison, everything else is skipped.
"""

MASK = (1 << 64) - 1
MULTIPLIER = 0x9E3779B97F4A7C15


def signature(shingle_set, permutations=64):
    if not shingle_set:
        return tuple([MASK] * permutations)
    signature_values = []
    for index in range(permutations):
        salt = (index + 1) * MULTIPLIER
        signature_values.append(min(((value ^ salt) * MULTIPLIER) & MASK for value in shingle_set))
    return tuple(signature_values)


def estimated_jaccard(left, right):
    if len(left) != len(right):
        raise ValueError("signatures must be the same length")
    if not left:
        return 0.0
    return sum(1 for a, b in zip(left, right) if a == b) / len(left)


def candidates(signatures, bands=8):
    """Map each band key to the ids that share it: the pairs worth checking."""
    if len(next(iter(signatures.values()))) % bands:
        raise ValueError("the signature length must divide into the bands")
    width = len(next(iter(signatures.values()))) // bands
    buckets = {}
    for key, values in signatures.items():
        for band in range(bands):
            chunk = values[band * width:(band + 1) * width]
            buckets.setdefault((band, chunk), set()).add(key)
    pairs = set()
    for members in buckets.values():
        if len(members) < 2:
            continue
        ordered = sorted(members)
        for first in range(len(ordered)):
            for second in range(first + 1, len(ordered)):
                pairs.add((ordered[first], ordered[second]))
    return sorted(pairs)
