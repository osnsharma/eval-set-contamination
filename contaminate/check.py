"""Per example: the closest document, the overlap, and the span that caused it.

The score is containment, not Jaccard: the fraction of the example's shingles
that also appear in the document. Jaccard punishes a document for being longer
than the example, which is exactly backwards for this question. A twenty word
eval question copied word for word into a two thousand word document has a
Jaccard near zero and is contaminated; containment says one, and one is right.

The span is what makes the report actionable. "72% similar" invites an argument;
"these 21 words appear word for word in document t07" does not.
"""

from dataclasses import dataclass

from .shingles import jaccard, shingles, tokens


@dataclass(frozen=True)
class Match:
    example_id: str
    doc_id: str
    containment: float
    jaccard: float
    span: str
    contaminated: bool
    label: str = ""

    def describe(self):
        return "%-6s %-6s contained %.2f jaccard %.2f  %-7s %r" % (
            self.example_id,
            self.doc_id or "-",
            self.containment,
            self.jaccard,
            "LEAKED" if self.contaminated else "clean",
            self.span[:70],
        )


def longest_span(words, doc_shingles, n=13):
    """The longest run of shared shingles, turned back into words."""
    best_start, best_run = 0, 0
    for start in range(max(1, len(words) - n + 1)):
        run = 0
        while True:
            index = start + run
            if index + n > len(words):
                break
            if shingles(words[index:index + n], n) <= doc_shingles:
                run += 1
            else:
                break
        if run > best_run:
            best_start, best_run = start, run
    if best_run == 0:
        return ""
    return " ".join(words[best_start:best_start + best_run + n - 1])


def containment(example_shingles, doc_shingles):
    """The share of the example that the document also contains."""
    if not example_shingles:
        return 0.0
    return len(example_shingles & doc_shingles) / len(example_shingles)


def check(example_id, text, corpus, n=13, threshold=0.5):
    """Compare one example against every document and keep the closest."""
    words = tokens(text)
    example_shingles = shingles(words, n)
    if not example_shingles:
        return Match(example_id, "", 0.0, 0.0, "", False)
    best = None
    for doc_id, doc_text in corpus.items():
        doc_words = tokens(doc_text)
        doc_shingles = shingles(doc_words, n)
        if not doc_shingles:
            continue
        score = containment(example_shingles, doc_shingles)
        if best is None or score > best.containment:
            best = Match(
                example_id,
                doc_id,
                score,
                jaccard(example_shingles, doc_shingles),
                longest_span(words, doc_shingles, n) if score else "",
                False,
            )
    if best is None:
        return Match(example_id, "", 0.0, 0.0, "", False)
    return Match(best.example_id, best.doc_id, best.containment, best.jaccard, best.span, best.containment >= threshold)


def scan(examples, corpus, n=13, threshold=0.5):
    """examples is a list of {"id", "text", "label"?}."""
    matches = []
    for item in examples:
        match = check(item["id"], item["text"], corpus, n, threshold)
        matches.append(Match(
            match.example_id, match.doc_id, match.containment, match.jaccard, match.span,
            match.contaminated, item.get("label", ""),
        ))
    return matches


def sweep(examples, corpus, thresholds, n=13):
    """How many leaked and clean examples get flagged at each threshold."""
    rows = []
    for threshold in thresholds:
        matches = scan(examples, corpus, n, threshold)
        leaked = [m for m in matches if m.label == "leaked"]
        clean = [m for m in matches if m.label == "clean"]
        rows.append(
            {
                "threshold": threshold,
                "flagged": sum(1 for m in matches if m.contaminated),
                "recall": (sum(1 for m in leaked if m.contaminated) / len(leaked)) if leaked else 1.0,
                "false_positives": sum(1 for m in clean if m.contaminated),
                "clean": len(clean),
            }
        )
    return rows
