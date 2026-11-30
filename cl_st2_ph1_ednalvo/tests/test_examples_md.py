import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import examples_md


class ExampleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        self.output = self.root / "output"
        self.scores = self.root / "scores.csv"
        self.reviewed = self.root / "reviewed.ndjson"
        self.loadings = self.root / "loadings.csv"
        self.loadings.write_text("type,_NAME_,loading,table\nprimary,v001,0.5,f1pos\nsecondary,v002,0.2,f1pos\n", encoding="utf-8")
        self.records = []

    def add(self, doc, score, text="essay", decision="keep"):
        self.records.append(dict(document_id=doc, decision=decision, filename=f"original {doc}.txt", filepath=f"phase/source/original {doc}.txt"))
        if text is not None:
            (self.corpus / f"{doc}.txt").write_text(text, encoding="utf-8")
        return f"{doc}.txt,{score}\n"

    def run_generator(self, scores, count=20):
        self.scores.write_text("filename,f1\n" + scores, encoding="utf-8")
        self.reviewed.write_text("\n".join(json.dumps(r) for r in self.records), encoding="utf-8")
        args = ["examples_md", "--scores-file", str(self.scores), "--corpus-dir", str(self.corpus),
                "--reviewed-file", str(self.reviewed), "--loadtable-file", str(self.loadings),
                "--output-dir", str(self.output), "--examples-per-pole", str(count)]
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()) as output:
            examples_md.main()
        return output.getvalue()

    def test_ranking_provenance_bad_inputs_and_rerun(self):
        scores = self.add("high", 10) + self.add("low", -2) + self.add("zero", 0)
        scores += self.add("bad", "oops") + self.add("inf", "inf") + self.add("missing", 20, None)
        scores += self.add("ambiguous", 30) + "unknown.txt,40\n"
        self.records.append(dict(self.records[-1]))
        report = self.run_generator(scores, 2)
        self.assertIn("Ambiguous mapping for ambiguous", report)
        self.assertIn("Missing mapping for unknown", report)
        self.assertIn("Invalid score", report)
        self.assertIn("Missing or unreadable", report)
        positive = (self.output / "f1_pos/f1_pos_001.md").read_text(encoding="utf-8")
        self.assertNotIn("Subcorpus", positive)
        self.assertIn("**Document ID:** high", positive)
        self.assertIn("**Filename:** original high.txt", positive)
        self.assertIn("**Filepath:** phase/source/original high.txt", positive)
        self.assertIn("v001 (0.500", positive)
        self.assertNotIn("v002", positive)
        self.assertIn("**Document ID:** low", (self.output / "f1_neg/f1_neg_001.md").read_text())
        user = self.output / "f1_pos/notes.md"
        user.write_text("user")
        self.run_generator(scores, 1)
        self.assertFalse((self.output / "f1_pos/f1_pos_002.md").exists())
        self.assertEqual(user.read_text(), "user")
        (self.output / "f1_pos/f1_pos_001.md").write_text("edited")
        with self.assertRaisesRegex(RuntimeError, "modified"):
            self.run_generator(scores, 1)

    def test_unowned_collision_and_signs(self):
        scores = self.add("a", -1) + self.add("b", -2)
        target = self.output / "f1_pos/f1_pos_001.md"
        target.parent.mkdir(parents=True)
        target.write_text("user")
        with self.assertRaises(FileExistsError):
            self.run_generator(scores)
        self.assertEqual(target.read_text(), "user")
        target.unlink()
        self.run_generator(scores)
        self.assertIn("**Document ID:** a", target.read_text())
        self.assertIn("**Document ID:** b", (self.output / "f1_neg/f1_neg_001.md").read_text())

    def test_text_reading(self):
        path = self.root / "text.md"
        path.write_text("## Redação\nEssay\n## Other\nOther", encoding="utf-8")
        self.assertEqual(examples_md.read_source_text(path), "Essay")


if __name__ == "__main__":
    unittest.main()