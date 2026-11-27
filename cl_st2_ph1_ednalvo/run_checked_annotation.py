#!/usr/bin/env python3
"""Run annotation with a unique manifest and verify its completion."""

import argparse
import json
import subprocess
import sys
import uuid
from collections import Counter
from pathlib import Path


def check_manifest(path: Path, require_full: bool) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    counts = data["counts"]
    items = data["items"]
    statuses = Counter(item["status"] for item in items)
    planned = counts["files_planned"]
    if not isinstance(planned, int) or planned <= 0 or len(items) != planned:
        raise ValueError("Manifest does not account for all planned files")
    if set(statuses) - {"success", "skipped_existing"}:
        raise ValueError("Manifest contains failed or unknown statuses")
    if (counts["failed"] != 0 or counts["succeeded"] != statuses["success"]
            or counts["skipped_existing"] != statuses["skipped_existing"]):
        raise ValueError("Manifest counts do not match its items")
    if require_full and (counts["files_discovered"] != planned
                         or data["processing"]["test_mode"]
                         or data["processing"]["start_filename"] is not None):
        raise ValueError("Manifest does not describe a full corpus run")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-dir", required=True, type=Path)
    parser.add_argument("--require-full", action="store_true")
    parser.add_argument("annotation_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    annotation_args = args.annotation_args
    if annotation_args and annotation_args[0] == "--":
        annotation_args = annotation_args[1:]
    if any(arg == "--manifest-file" or arg.startswith("--manifest-file=") for arg in annotation_args):
        parser.error("--manifest-file is managed by this wrapper")
    args.manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest = args.manifest_dir.resolve() / f"checked_annotation_{uuid.uuid4().hex}.json"
    script = Path(__file__).resolve().with_name("anote_composicoes.py")
    result = subprocess.run([sys.executable, str(script), *annotation_args, "--manifest-file", str(manifest)])
    if result.returncode:
        print(f"Annotation failed with exit status {result.returncode}.", file=sys.stderr)
        return result.returncode if result.returncode > 0 else 128 - result.returncode
    try:
        check_manifest(manifest, args.require_full)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Annotation manifest validation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Annotation manifest validated: {manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())