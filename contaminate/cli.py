"""Command line: scan an eval set, or sweep the threshold."""

import argparse
import json
import sys

from .check import scan, sweep


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def cmd_scan(args):
    examples = load(args.examples)
    corpus = load(args.corpus)
    matches = scan(examples, corpus, n=args.n, threshold=args.threshold)
    print("%d examples, %d documents, %d word shingles, threshold %.2f" % (len(examples), len(corpus), args.n, args.threshold))
    for match in matches:
        print("  " + match.describe())
    flagged = [match for match in matches if match.contaminated]
    print("\nflagged %d of %d" % (len(flagged), len(matches)))
    return 0


def cmd_sweep(args):
    examples = load(args.examples)
    corpus = load(args.corpus)
    thresholds = [float(value) for value in args.thresholds.split(",")]
    rows = sweep(examples, corpus, thresholds, n=args.n)
    print("%-10s %8s %8s %16s" % ("threshold", "flagged", "recall", "false positives"))
    for row in rows:
        print(
            "%-10.2f %8d %8.2f %16d"
            % (row["threshold"], row["flagged"], row["recall"], row["false_positives"])
        )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="eval-set-contamination",
        description="Check whether eval examples appear in a training corpus.",
    )
    subs = parser.add_subparsers(dest="command", required=True)

    scan_cmd = subs.add_parser("scan", help="check every example against the corpus")
    scan_cmd.add_argument("--examples", required=True)
    scan_cmd.add_argument("--corpus", required=True)
    scan_cmd.add_argument("--threshold", type=float, default=0.5)
    scan_cmd.add_argument("--n", type=int, default=13)
    scan_cmd.set_defaults(func=cmd_scan)

    sweep_cmd = subs.add_parser("sweep", help="show recall and false positives across thresholds")
    sweep_cmd.add_argument("--examples", required=True)
    sweep_cmd.add_argument("--corpus", required=True)
    sweep_cmd.add_argument("--thresholds", default="0.2,0.3,0.4,0.5,0.6,0.7,0.8")
    sweep_cmd.add_argument("--n", type=int, default=13)
    sweep_cmd.set_defaults(func=cmd_sweep)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
