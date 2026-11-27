import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compilar_composicoes as compiler
import inventario_composicoes as inventory


class CompilationTests(unittest.TestCase):
    def test_decisions_exports_and_safety(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            source.mkdir()
            (source / "123 (0001-002).txt").write_bytes(b"first text")
            (source / "123 (0001-002)-2.txt").write_bytes(b"second text")
            (source / "broken.txt").write_bytes(b"third text")
            original = inventory.build_inventory(source, root)
            decisions = {}
            for row in original:
                decisions[row["filepath"]] = dict(sha256=row["sha256"], validation_flags=row["validation_flags"],
                    action="remove" if "-2.txt" in row["filename"] else "keep", rationale="reviewed")
                if row["filename"] == "broken.txt":
                    decisions[row["filepath"]].update(candidate_id="456", process_id=None)
            decisions_file = root / "decisions.json"
            decisions_file.write_text(json.dumps(decisions), encoding="utf-8")
            output, working = root / "reviewed", root / "working"
            rows = compiler.compile_corpus(source, root, decisions_file, output, working)
            self.assertEqual(len(list(working.iterdir())), 2)
            self.assertEqual(compiler.prepare(original, decisions), rows)
            self.assertEqual([json.loads(s) for s in output.with_suffix(".ndjson").read_text().splitlines()], rows)
            with output.with_suffix(".tsv").open(encoding="utf-8", newline="") as stream:
                tsv = list(csv.DictReader(stream, delimiter="\t"))
            workbook = load_workbook(output.with_suffix(".xlsx"))
            values = list(workbook.active.values)
            self.assertEqual(values[0], compiler.FIELDS)
            for row, tsv_row, xlsx_row in zip(rows, tsv, values[1:]):
                for field, cell in zip(compiler.FIELDS, xlsx_row):
                    value = row[field]
                    self.assertEqual(tsv_row[field], "" if value is None else str(value))
                    self.assertEqual(cell, None if value == "" else value)
                if row["decision"] == "keep":
                    self.assertEqual((working / (row["document_id"] + ".txt")).read_bytes(), (root / row["filepath"]).read_bytes())
            workbook.close()
            with self.assertRaisesRegex(ValueError, "already exists"):
                compiler.compile_corpus(source, root, decisions_file, output, working)
            (source / "broken.txt").write_text("changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                compiler.prepare(inventory.build_inventory(source, root), decisions)
            (source / "broken.txt").unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                compiler.prepare(inventory.build_inventory(source, root), decisions)
            (source / "new.txt").write_text("new")
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                compiler.prepare(inventory.build_inventory(source, root), {k: v for k, v in decisions.items() if not k.endswith("broken.txt")})


if __name__ == "__main__":
    unittest.main()