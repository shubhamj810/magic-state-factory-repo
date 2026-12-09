#!/usr/bin/env python3
"""One-off migration: the repository's new folder layout, in the catalogue's paths.

    python master_catalog/migrations/repo_layout_2026_12_08.py [--dry-run]

On 8 December 2026 the top level was regrouped: the protocol sources moved under
sources/, the certificate folders under certificates/, the shared code under tools/
and the theory notes under docs/. Rows and header text name files by their path from
the repository root, so this rewrites every such path to its new place. A path counts
when the character before it is not part of a path, which leaves URLs and paths into
other repositories alone. Only those paths change. Idempotent.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import catalogfile as CF                                          # noqa: E402
import distance_policy_2026_11_07 as DP                           # noqa: E402
import verify_catalog as VC                                       # noqa: E402

MOVES = {
    "classification": "sources/classification",
    "borrowed_identities": "sources/borrowed_identities",
    "transversal_t_codes": "sources/transversal_t_codes",
    "symmetry_sat_search": "sources/symmetry_sat_search",
    "round1_certificates": "certificates/round1",
    "round2_certificates": "certificates/round2",
    "round6_certificates": "certificates/round6",
    "theorem_certificates": "certificates/theorems",
    "tropidist_certificates": "certificates/tropidist",
    "zaratan_certificates": "certificates/zaratan",
    "factorylib": "tools/factorylib",
    "parent_first": "tools/parent_first",
    "theory": "docs/theory",
}
OLD = re.compile(r"(?<![A-Za-z0-9_./-])(" + "|".join(sorted(MOVES, key=len, reverse=True)) + r")/")


def move(value):
    """Every string inside `value`, with old root-relative paths rewritten."""
    if isinstance(value, str):
        return OLD.sub(lambda m: MOVES[m.group(1)] + "/", value)
    if isinstance(value, list):
        return [move(item) for item in value]
    if isinstance(value, dict):
        return {key: move(item) for key, item in value.items()}
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    payload = CF.load_all()
    changed = 0
    for key in list(payload):
        if key != "factories":
            payload[key] = move(payload[key])
    for index, row in enumerate(payload["factories"]):
        moved = move(row)
        changed += moved != row
        payload["factories"][index] = moved
    rows = payload["factories"]
    residue = (VC.duplicate_label_problems(rows) + VC.provenance_problems(payload)
               + VC.citation_problems(payload) + VC.header_problems(payload))
    if residue:
        for kind, detail in residue[:20]:
            print(f"  - {kind}: {detail}")
        raise SystemExit("the catalogue fails a file-level check; nothing written")
    print(f"{changed} row(s) change")
    if args.dry_run or not DP._changes(payload):
        print("nothing written" + (": dry run" if args.dry_run else ""))
        return 0
    CF.write_all(payload)
    print("wrote master_catalog.json, master_catalog_large.json and MASTER_CATALOG.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
