#!/usr/bin/env python3
"""Apply reviewed source decisions and compile an unchanged working corpus."""

import argparse
import csv
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path

from openpyxl import Workbook

import inventario_composicoes as inventory


PHASE = Path(__file__).resolve().parent
BASE = PHASE / "corpus/00_fontes/composicoes_de_admissao_universitaria"
DECISIONS = BASE.with_name(BASE.name + "_decisoes.json")
OUTPUT = BASE.with_name(BASE.name + "_revisado")
WORKING = PHASE / "corpus/01_composicoes"
FIELDS = inventory.FIELDS + ("decision", "review_status", "effective_candidate_id",
                             "effective_process_id", "rationale", "document_id")


def prepare(rows, decisions):
    by_path = {r["filepath"]: r for r in rows}
    if len(by_path) != len(rows):
        raise ValueError("Duplicate source paths")
    missing = set(decisions) - set(by_path)
    if missing:
        raise ValueError(f"Reviewed source missing: {sorted(missing)}")
    result = []
    for row in rows:
        review = decisions.get(row["filepath"])
        if review:
            if row["sha256"] != review["sha256"] or row["validation_flags"] != review["validation_flags"]:
                raise ValueError(f"Reviewed source or flags changed: {row['filepath']}")
            if review["action"] not in ("keep", "remove"):
                raise ValueError(f"Invalid decision: {row['filepath']}")
        elif row["validation_flags"]:
            raise ValueError(f"Unreviewed flags: {row['filepath']}: {row['validation_flags']}")
        action = review["action"] if review else "keep"
        candidate = review.get("candidate_id", row["candidate_id"]) if review else row["candidate_id"]
        process = review.get("process_id", row["process_id"]) if review else row["process_id"]
        document_id = "doc_" + hashlib.sha256(row["filepath"].encode("utf-8")).hexdigest() if action == "keep" else None
        result.append(dict(row, decision=action, review_status="reviewed" if review else "unflagged",
                           effective_candidate_id=candidate, effective_process_id=process,
                           rationale=review.get("rationale", "") if review else "", document_id=document_id))
    included = [r for r in result if r["decision"] == "keep"]
    for field in ("effective_candidate_id", "effective_process_id", "document_id"):
        counts = Counter(r[field] for r in included if r[field] is not None)
        if any(n > 1 for n in counts.values()):
            raise ValueError(f"Duplicate included {field}; further review required")
    return result


def write_exports(rows, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.with_suffix(".ndjson").open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    with output.with_suffix(".tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "manifest"
    sheet.append(FIELDS)
    for row_number, row in enumerate(rows, start=2):
        sheet.append([row[field] for field in FIELDS])
        for cell in sheet[row_number]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
    workbook.save(output.with_suffix(".xlsx"))
    workbook.close()


def compile_corpus(source, root, decisions_path, output, working):
    root, working = Path(root).resolve(), Path(working).resolve()
    with Path(decisions_path).open(encoding="utf-8") as stream:
        decisions = json.load(stream)
    rows = prepare(inventory.build_inventory(source, root), decisions)
    if working.exists():
        raise ValueError(f"Working corpus already exists; refusing to overwrite: {working}")
    working.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".compilation-", dir=working.parent) as temp:
        staged = Path(temp) / "corpus"
        staged.mkdir()
        for row in rows:
            if row["decision"] == "keep":
                data = (root / row["filepath"]).read_bytes()
                if hashlib.sha256(data).hexdigest() != row["sha256"]:
                    raise ValueError(f"Source changed during compilation: {row['filepath']}")
                (staged / (row["document_id"] + ".txt")).write_bytes(data)
        write_exports(rows, Path(output))
        staged.rename(working)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=inventory.DEFAULT_SOURCE)
    parser.add_argument("--decisions", type=Path, default=DECISIONS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--working", type=Path, default=WORKING)
    args = parser.parse_args()
    try:
        rows = compile_corpus(args.source, inventory.ROOT, args.decisions, args.output, args.working)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Compilation failed: {exc}\n")
    print(f"Sources: {len(rows)}; included: {sum(r['decision'] == 'keep' for r in rows)}; excluded: {sum(r['decision'] == 'remove' for r in rows)}")


if __name__ == "__main__":
    main()