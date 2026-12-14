#!/usr/bin/env python3
"""Make control problems for QEDist-RS: catalogue rows with random check wires deleted.

    python certificates/qedist/controls.py LABEL [LABEL ...] --out DIR [--per-row 3] [--seed 1]

Deleting check wires lowers a row's distance and keeps the structure of its
checks.  The catalogue's own sweep (`faultcore.distance_report`, exhaustive
meet-in-the-middle, sharing no code with QEDist) pins each variant's exact
distance up to weight 7; a variant it cannot pin, or of distance 1, is skipped.
Each kept variant is written as a QEDist input with no witness, and
``DIR/truth.json`` records the deleted wires, the distance and the sweep's
witness.  QEDist-RS is then run on the variants blind (``--exact``), and
`assemble.py` requires its distance to be the sweep's on every one.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import convert as CV                                             # noqa: E402

sys.path.insert(0, str(CV.REPO / "master_catalog"))
import faultcore as FC                                           # noqa: E402


def variant_columns(columns, k, N, dropped):
    """The columns with the wires in ``dropped`` deleted and the rest renumbered."""
    keep = [w for w in range(N) if w not in dropped]
    new = {w: i for i, w in enumerate(keep)}
    return [sorted(new[w] for w in c if w in new) for c in columns], len(keep)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("labels", nargs="+")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--per-row", type=int, default=3)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    rows = CV.catalogue_rows()
    truth = {}
    for label in args.labels:
        row = rows[label]
        k, N, columns = row["k"], row["N"], CV.columns_of(row)
        made = tries = 0
        while made < args.per_row and tries < 10 * args.per_row:
            tries += 1
            dropped = sorted(rng.sample(range(k, N), rng.randint(1, min(4, N - k))))
            cols, n_wires = variant_columns(columns, k, N, set(dropped))
            report = FC.distance_report(cols, k, n_wires, ceiling=7)
            d = report["d_exact"]
            if d is None or d < 2:
                continue
            name = f"{label}-v{made}"
            code = CV.code_for(name, cols, k, n_wires)
            (args.out / f"{name}.json").write_bytes(CV.encode(code))
            truth[name] = {"base": label, "dropped_wires": dropped, "d": d,
                           "witness": sorted(report["witness"]),
                           "input_sha256": CV.sha256(code)}
            made += 1
            print(f"{name}: {len(dropped)} check wire(s) deleted, d = {d}")
    (args.out / "truth.json").write_text(json.dumps(truth, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
