# eval-set-contamination

Check whether an eval set has leaked into a training corpus, and see the exact span that caused each flag.

```
$ python3 demo.py
13 eval examples against 6 corpus documents, 13 word shingles

at a containment threshold of 0.50:
  q01    t01    contained 1.00 jaccard 0.30  LEAKED  'returns are free within thirty days of delivery start the return from '
  q02    t03    contained 1.00 jaccard 0.33  LEAKED  'the warranty covers manufacturing faults for two years from the date o'
  q03    t04    contained 1.00 jaccard 0.48  LEAKED  'an invoice copy can be downloaded from the order history page at any t'
  q04    t02    contained 1.00 jaccard 0.38  LEAKED  'standard shipping takes three working days and costs nothing over fift'
  q05    t06    contained 1.00 jaccard 0.47  LEAKED  'you can pause a subscription for up to three months from the subscript'
  q06    t01    contained 0.00 jaccard 0.00  clean   ''
  q07    t01    contained 0.00 jaccard 0.00  clean   ''
  q08    t01    contained 0.00 jaccard 0.00  clean   ''
  q09    t01    contained 0.00 jaccard 0.00  clean   ''
  q10    t01    contained 0.00 jaccard 0.00  clean   ''
  q11    t01    contained 0.64 jaccard 0.18  LEAKED  'days of delivery start the return from the order page and a prepaid la'
  q12    t01    contained 0.00 jaccard 0.00  clean   ''
  q13    t02    contained 0.31 jaccard 0.16  clean   'orders placed after four in the afternoon are picked the following mor'

the same set, as the threshold moves:
  threshold   flagged   recall  false positives
  0.20              7     0.86                1
  0.30              7     0.86                1
  0.40              6     0.86                0
  0.50              6     0.86                0
  0.60              6     0.86                0
  0.70              5     0.71                0
  0.80              5     0.71                0

what no threshold can fix: 1 of the leaked examples are paraphrases
  q12: 'How long after the courier picks up my parcel does the money come back to my card?'

shingle matching finds copied text. It cannot find a question rewritten in
different words, and turning the threshold down does not change that.
```

No dependencies, no API key. Python 3.9 or newer, standard library only.

## Containment, not Jaccard

The score is the share of the *example's* shingles that also appear in the document. Jaccard is the obvious choice and it is the wrong one here: a twenty word eval question copied word for word into a two thousand word document has a Jaccard near zero, because the document contributes thousands of shingles the example does not have. Containment says one, and one is the right answer to "was this example in the training data".

The demo makes the difference visible: the five copied questions score 1.00 containment and between 0.30 and 0.48 Jaccard. A tool that reported Jaccard with a 0.5 threshold would have called every one of them clean.

## What the report gives you

- **The closest document and the span.** Not "72% similar" but the copied words themselves, which is the difference between a report someone argues with and a report someone fixes.
- **A threshold sweep** with recall and false positives against whatever labels the eval set carries. On the bundled set, 0.40 to 0.60 is the clean band: 6 of 7 leaks caught, no clean question flagged. At 0.20 and 0.30 a clean question that quotes a shipping paragraph verbatim gets flagged too. At 0.70 the one-word-changed copy drops out.

## What no threshold fixes

One leaked question in the set is a paraphrase: "How long after the courier picks up my parcel does the money come back to my card?" against a document that says refunds land five working days after collection. Containment is zero. Shingle matching finds copied text and cannot see a rewrite, and lowering the threshold does not change that; it only adds false positives from boilerplate.

The honest use of this tool is as a first pass that is cheap and exact about what it does find, followed by a semantic check for the paraphrase case. A tool that claimed to catch both would be claiming something shingles cannot do.

## Command line

```
$ python3 -m contaminate sweep --examples data/examples.json --corpus data/corpus.json
threshold   flagged   recall  false positives
0.20              7     0.86                1
0.30              7     0.86                1
0.40              6     0.86                0
0.50              6     0.86                0
0.60              6     0.86                0
0.70              5     0.71                0
0.80              5     0.71                0
```

```
$ python3 -m contaminate scan --examples data/examples.json --corpus data/corpus.json --threshold 0.5
```

`--n` sets the shingle length (13 words by default). Shorter shingles catch more and flag more boilerplate; thirteen is the usual compromise.

## Layout

```
contaminate/shingles.py  word tokens, hashed n-grams, exact Jaccard
contaminate/minhash.py   signatures and banded candidate pairs for large corpora
contaminate/check.py     containment, the matched span, scan and sweep
contaminate/cli.py       scan and sweep
data/examples.json       13 labelled eval questions
data/corpus.json         6 corpus documents
demo.py                  the run printed above
```

`minhash.py` is what makes a large corpus tractable: signatures estimate Jaccard and bands cut the pairs down to those worth comparing exactly. `check()` compares every document because the bundled corpus is small, and swapping in `candidates()` is a two-line change when it is not.

## Tests

```
$ python3 -m unittest discover -s tests -p 'test_*.py'
Ran 34 tests in 0.009s

OK
```

34 tests: tokenising and shingling including the short-text case, Jaccard on identical and unrelated texts, MinHash determinism, estimate accuracy against the truth, banded candidate generation, containment, span extraction, verbatim, near-verbatim, paraphrase and clean examples, the sweep arithmetic, and the CLI.

## What it does not do

- No semantic matching. A paraphrase is invisible, by construction.
- No cross-language matching, and no stemming: "returns" and "returned" are different tokens.
- Word shingles only. Code, tables and JSON need a different tokeniser or they will look clean when they are not.
- The sweep needs labels. Without them it still reports containment and spans, but there is nothing to measure recall against.
