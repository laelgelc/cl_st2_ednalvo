import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook


SCRIPT = Path(__file__).resolve().parents[1] / "inventario_composicoes.py"
spec = importlib.util.spec_from_file_location("inventory", SCRIPT)
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)


class InventoryTests(unittest.TestCase):
    def test_inventory_and_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            examples = {
                "32610 (0463-002).txt": b"one two\nthree",
                "32674 (0460-006)(2).txt": b"same",
                "32677 (0460-015) REV.txt": b"same",
                "34376 (0505-026)-2.txt": b"test",
                "34410 (0500-018)_revisao.txt": b"test2",
                "33083_(0496-015).txt": b"test3",
                "33167_0410-030.txt": b"test4",
                "38975 (0476-012).txt": b"",
                "invalid.txt": b"\xff",
                "32610 (0463-002) copy.txt": b"different",
            }
            for name, content in examples.items():
                (source / name).write_bytes(content)
            rows = inventory.build_inventory(source, root)
            by_name = {row["filename"]: row for row in rows}
            self.assertEqual(len(rows), len(examples))
            self.assertEqual(by_name["32610 (0463-002).txt"]["word_count"], 3)
            self.assertEqual(by_name["33167_0410-030.txt"]["process_id"], "0410-030")
            self.assertEqual(by_name["32674 (0460-006)(2).txt"]["filename_suffix"], "(2)")
            for name in list(examples)[:7]:
                self.assertIsNotNone(by_name[name]["candidate_id"])
            self.assertIn("empty_file", by_name["38975 (0476-012).txt"]["validation_flags"])
            self.assertIn("invalid_utf8", by_name["invalid.txt"]["validation_flags"])
            self.assertIsNone(by_name["invalid.txt"]["word_count"])
            self.assertIn("duplicate_candidate_id", by_name["32610 (0463-002).txt"]["validation_flags"])
            self.assertIn("duplicate_sha256", by_name["32674 (0460-006)(2).txt"]["validation_flags"])
            output = root / "manifest"
            inventory.write_exports(rows, output)
            with output.with_suffix(".ndjson").open(encoding="utf-8") as f:
                self.assertEqual([json.loads(line) for line in f], rows)
            with output.with_suffix(".tsv").open(encoding="utf-8", newline="") as f:
                tsv = list(csv.DictReader(f, delimiter="\t"))
            workbook = load_workbook(output.with_suffix(".xlsx"), data_only=False)
            values = list(workbook.active.values)
            self.assertEqual(values[0], inventory.FIELDS)
            for original, tsv_row, xlsx_row in zip(rows, tsv, values[1:]):
                for field, cell in zip(inventory.FIELDS, xlsx_row):
                    value = original[field]
                    self.assertEqual(tsv_row[field], "" if value is None else str(value))
                    self.assertEqual(cell, None if value == "" else value)
            workbook.close()

    def test_missing_source_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                inventory.build_inventory(Path(directory) / "missing", directory)


if __name__ == "__main__":
    unittest.main()