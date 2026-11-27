import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_checked_annotation import check_manifest


class ManifestCheckTests(unittest.TestCase):
    def test_completion_and_failures(self):
        data = {"counts": {"files_planned": 2, "files_discovered": 2, "failed": 0,
                           "succeeded": 1, "skipped_existing": 1},
                "items": [{"status": "success"}, {"status": "skipped_existing"}],
                "processing": {"test_mode": False, "start_filename": None}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps(data))
            check_manifest(path, True)
            data["items"].pop()
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                check_manifest(path, True)
            data["items"].append({"status": "failed"})
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                check_manifest(path, False)
            data["items"][1]["status"] = "skipped_existing"
            data["processing"]["test_mode"] = True
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                check_manifest(path, True)


if __name__ == "__main__":
    unittest.main()