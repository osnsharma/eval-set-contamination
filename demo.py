"""Scan a small eval set against a corpus, then sweep the threshold."""

import json
from pathlib import Path

from contaminate.check import scan, sweep

examples = json.loads(Path("data/examples.json").read_text(encoding="utf-8"))
corpus = json.loads(Path("data/corpus.json").read_text(encoding="utf-8"))

print("%d eval examples against %d corpus documents, 13 word shingles" % (len(examples), len(corpus)))
print("\nat a containment threshold of 0.50:")
for match in scan(examples, corpus, threshold=0.5):
    print("  " + match.describe())

print("\nthe same set, as the threshold moves:")
print("  %-10s %8s %8s %16s" % ("threshold", "flagged", "recall", "false positives"))
for row in sweep(examples, corpus, [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]):
    print("  %-10.2f %8d %8.2f %16d" % (row["threshold"], row["flagged"], row["recall"], row["false_positives"]))

missed = [m for m in scan(examples, corpus, threshold=0.5) if m.label == "leaked" and not m.contaminated]
print("\nwhat no threshold can fix: %d of the leaked examples are paraphrases" % len(missed))
for match in missed:
    print("  %s: %r" % (match.example_id, next(e["text"] for e in examples if e["id"] == match.example_id)))
print("\nshingle matching finds copied text. It cannot find a question rewritten in")
print("different words, and turning the threshold down does not change that.")
