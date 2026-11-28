import csv
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compute_dfm_normalizado as dfm


class CountingTests(unittest.TestCase):
    def test_numeric_groups_and_comments(self):
        text = "word {1, 1, 7.2, 999} {} {FO: 1} {1, FO: x} {999} <!-- {1} -->"
        counts, wcount, unknown = dfm.count_tags_in_text(text, {"1", "7.2"})
        self.assertEqual(counts, Counter({"1": 3, "7.2": 1}))
        self.assertEqual(wcount, 3)
        self.assertEqual(unknown, Counter({"999": 2}))

    def test_cli_single_corpus_raw_and_normalised(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "a.txt").write_text("a {1, 1, 7.2, 999} b {999} {} {FO: 1}", encoding="utf-8")
            (corpus / "b.txt").write_text("empty {} {FO: note}", encoding="utf-8")
            tagset = root / "tagset.md"
            tagset.write_text("1. one\n7.2. decimal\n900. summary\n", encoding="utf-8")
            script = Path(dfm.__file__)
            for raw in (False, True):
                output = root / ("raw.tsv" if raw else "normalised.tsv")
                command = [sys.executable, str(script), "--input-dir", str(corpus),
                           "--output-dir", str(output), "--tagset", str(tagset)]
                if raw:
                    command.append("--raw-count")
                result = subprocess.run(command, capture_output=True, text=True, check=True)
                self.assertIn("999: 2", result.stderr)
                self.assertIn("zero valid numerical annotation groups", result.stderr)
                with output.open(encoding="utf-8", newline="") as stream:
                    reader = csv.DictReader(stream, delimiter="\t")
                    self.assertEqual(reader.fieldnames, ["filename", "wcount", "v001", "v007_2", "v900"])
                    rows = list(reader)
                self.assertEqual(rows[0], {"filename": "a.txt", "wcount": "2",
                                           "v001": "2" if raw else "1000",
                                           "v007_2": "1" if raw else "500", "v900": "0"})
                self.assertEqual(rows[1], {"filename": "b.txt", "wcount": "0",
                                           "v001": "0", "v007_2": "0", "v900": "0"})


if __name__ == "__main__":
    unittest.main()