#!/usr/bin/env python3
"""One-off migration: record what QEDist-RS proves on the catalogue.

    python master_catalog/migrations/qedist_certificates_2026_12_14.py [--dry-run]

QEDist-RS, the Rust solver of QEDist (J. Y. Lee, arXiv:2611.21709;
github.com/yeon-lee/QEDist), was run on the CSS form of the circuits whose
distance rests on a single certificate, and briefly on the open rows.  The
results, bound to each row by the SHA-256 of its columns, are in
``certificates/qedist/certificates.json`` and ``witnesses.json``.

1.  **A second proof.**  Where QEDist-RS excluded every harmful fault below the
    row's exact ``d``, the row's ``d_certified_evidence`` gains an entry for
    ``certificates/qedist/certificates.json`` and its ``d_certified_source`` a
    clause naming it.  ``d`` and ``d_certified`` do not change.
2.  **An upper bound on an open row.**  A fault QEDist-RS found, lighter than
    any the row stores, becomes ``d_upper`` and ``d_witness``; `verify_catalog`
    re-checks it.  ``d`` does not change.

No label changes.  Every changed row passes `verify_catalog.verify_row` in
full before anything is written, and a second run writes nothing.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOGUE = HERE.parent
REPO = CATALOGUE.parent
sys.path.insert(0, str(CATALOGUE))

import catalogfile as CF                                          # noqa: E402
import constructions as CO                                        # noqa: E402
import verify_catalog as VC                                       # noqa: E402

FOLDER = REPO / "certificates" / "qedist"
CERTIFICATES = FOLDER / "certificates.json"
WITNESSES = FOLDER / "witnesses.json"
EVIDENCE_FILE = "certificates/qedist/certificates.json"
SOURCE = ("independently, QEDist-RS 1.0.0 (J. Y. Lee, arXiv:2611.21709; "
          "github.com/yeon-lee/QEDist at dd6a78c) run on Zaratan on 14 December "
          "2026: no harmful fault of weight below {d} "
          "(certificates/qedist/certificates.json, record {label})")


def bound(row, record):
    for key in ("n", "k", "N"):
        if row[key] != record[key]:
            raise SystemExit(f"{record['label']}: {key} is {row[key]}, the record "
                             f"says {record[key]}")
    if CO.digest(row["columns"]) != record["columns_sha256"]:
        raise SystemExit(f"{record['label']}: the columns are not the ones "
                         f"QEDist-RS was run on")


def apply(payload, certificates, witnesses):
    rows = {row["catalog_label"]: row for row in payload["factories"]}
    changed = {}
    tool = certificates["tool"]
    entry = {"file": EVIDENCE_FILE, "method": certificates["method"], "tool": tool}
    for record in certificates["records"]:
        row = rows[record["label"]]
        bound(row, record)
        if not (row["d_is_exact"] and CF.rests_on_certificate(row)):
            raise SystemExit(f"{record['label']}: not an exact row whose d rests "
                             f"on a certificate")
        if record["lower_bound"] != row["d"]:
            raise SystemExit(f"{record['label']}: QEDist-RS proves d >= "
                             f"{record['lower_bound']}, the row says d = {row['d']}")
        before = json.dumps(row, sort_keys=True)
        if entry not in row["d_certified_evidence"]:
            row["d_certified_evidence"].append(dict(entry))
        clause = SOURCE.format(d=row["d"], label=record["label"])
        if clause not in row["d_certified_source"]:
            row["d_certified_source"] += "; " + clause
        if json.dumps(row, sort_keys=True) != before:
            changed[record["label"]] = row
    for record in witnesses["records"]:
        row = rows[record["label"]]
        bound(row, record)
        if row["d_is_exact"]:
            raise SystemExit(f"{record['label']}: an upper bound for an exact row")
        if record["weight"] <= row["d"]:
            raise SystemExit(f"{record['label']}: a fault of weight "
                             f"{record['weight']} at or below the proved floor "
                             f"{row['d']}")
        if row.get("d_upper") is None or record["weight"] < row["d_upper"]:
            row["d_upper"], row["d_witness"] = record["weight"], list(record["witness"])
            changed[record["label"]] = row
    return list(changed.values())


def _changes(payload):
    """Whether writing ``payload`` would change any of the three files."""
    real = (CF.CATALOG_JSON, CF.CATALOG_LARGE_JSON, CF.CATALOG_MD)
    with tempfile.TemporaryDirectory() as scratch:
        trial = [Path(scratch) / path.name for path in real]
        if real[1].exists():
            trial[1].write_text("", encoding="utf-8")
        CF.write_all(payload, *trial)
        return any((path.read_text(encoding="utf-8") if path.exists() else None)
                   != (out.read_text(encoding="utf-8") if out.exists() else None)
                   for path, out in zip(real, trial))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    payload = CF.load_all()
    certificates = json.loads(CERTIFICATES.read_text(encoding="utf-8"))
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))
    changed = apply(payload, certificates, witnesses)
    for row in changed:
        if row["d_is_exact"]:
            print(f"  {row['catalog_label']}: second proof of d = {row['d']}")
        else:
            print(f"  {row['catalog_label']}: {row['d']} <= d <= {row['d_upper']}")
    for row in changed:
        started = time.time()
        _facts, problems = VC.verify_row(row)
        print(f"  verified {row['catalog_label']} in {time.time() - started:.0f}s"
              + ("" if not problems else f": {problems}"), flush=True)
        if problems:
            raise SystemExit("a changed row fails verification; nothing written")
    residue = [p for row in payload["factories"] for p in VC.certificate_problems(row)]
    residue += VC.header_problems(payload)
    if residue:
        for kind, detail in residue:
            print(f"  - {kind}: {detail}")
        raise SystemExit("the catalogue fails a file-level check; nothing written")
    print(f"{len(changed)} row(s) changed")
    if args.dry_run or not _changes(payload):
        print("nothing written" + (": dry run" if args.dry_run else ""))
        return 0
    CF.write_all(payload)
    VC.persist_metric_cache()
    print("wrote master_catalog.json, master_catalog_large.json and "
          "MASTER_CATALOG.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
