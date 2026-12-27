import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from contaminate.cli import main

EXAMPLES = [
    {"id": "q1", "label": "leaked", "text": "Returns are free within thirty days of delivery and the label is prepaid and arrives by email within a few minutes of starting."},
    {"id": "q2", "label": "clean", "text": "Can I use two gift cards on the same order at checkout?"},
]
CORPUS = {
    "t01": "Returns are free within thirty days of delivery and the label is prepaid and arrives by email within a few minutes of starting. Opened items are accepted.",
}


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        root = Path(self.dir.name)
        self.examples = root / "examples.json"
        self.examples.write_text(json.dumps(EXAMPLES), encoding="utf-8")
        self.corpus = root / "corpus.json"
        self.corpus.write_text(json.dumps(CORPUS), encoding="utf-8")

    def test_scan_prints_each_example_and_a_total(self):
        code, text = run(["scan", "--examples", str(self.examples), "--corpus", str(self.corpus)])
        self.assertEqual(code, 0)
        self.assertIn("LEAKED", text)
        self.assertIn("flagged 1 of 2", text)

    def test_the_threshold_can_be_changed(self):
        _code, text = run(
            ["scan", "--examples", str(self.examples), "--corpus", str(self.corpus), "--threshold", "0.0"]
        )
        self.assertIn("flagged 2 of 2", text)

    def test_sweep_prints_a_row_per_threshold(self):
        code, text = run(
            ["sweep", "--examples", str(self.examples), "--corpus", str(self.corpus), "--thresholds", "0.5,0.9"]
        )
        self.assertEqual(code, 0)
        self.assertIn("false positives", text)
        self.assertEqual(len([line for line in text.splitlines() if line.strip().startswith("0.")]), 2)


if __name__ == "__main__":
    unittest.main()
