#!/usr/bin/env python3
"""Write a catalogue row as the CSS code whose Z-sector distance is the row's distance.

    python certificates/qedist/convert.py LABEL [LABEL ...] --out DIR [--witness]

A set of rotations (columns) is a harmful accepted fault when the XOR of its
columns is zero on every check wire and nonzero on some output wire.  With
``hx`` the check-wire rows ``H`` (wires ``k..N-1``) and ``hz`` a basis of the
kernel of ``[H; L]`` (``L`` the output rows, wires ``0..k-1``), a Z-type
logical operator of the CSS code is a vector ``z`` with ``H z = 0`` outside
``ker [H; L]``: ``H z = 0`` and ``L z != 0``.  So the Z-sector distance is the
row's distance, and QEDist-RS is run with ``--sector z``.

The output is QEDist's ``cssdist.code.v1`` JSON, one column per rotation in the
row's stored order.  ``--witness`` adds the row's ``d_witness`` as a supplied Z
witness.  The bytes depend only on the row, so `assemble.py` rebuilds each input
and compares its SHA-256 with the one recorded when QEDist-RS ran.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "master_catalog"))


def wire_rows(columns, wires):
    """For each wire, the bitmask of the columns that touch it."""
    out = []
    for w in wires:
        mask = 0
        for j, column in enumerate(columns):
            if w in column:
                mask |= 1 << j
        out.append(mask)
    return out


def kernel(rows, n):
    """A basis (bitmasks over ``n`` columns) of ``{x : r.x = 0 for every row r}``."""
    pivots = {}                               # pivot column -> fully reduced row
    for r in rows:
        for p, pr in pivots.items():
            if r >> p & 1:
                r ^= pr
        if r:
            p = (r & -r).bit_length() - 1
            for q in list(pivots):
                if pivots[q] >> p & 1:
                    pivots[q] ^= r
            pivots[p] = r
    basis = []
    for f in (j for j in range(n) if j not in pivots):
        x = 1 << f
        for p, pr in pivots.items():
            if pr >> f & 1:
                x |= 1 << p
        basis.append(x)
    return basis


def support(mask):
    return [j for j in range(mask.bit_length()) if mask >> j & 1]


def harmful(columns, k, fault):
    """Whether ``fault`` (column indices) is a harmful accepted fault."""
    acc = 0
    for j in fault:
        for w in columns[j]:
            acc ^= 1 << w
    return len(set(fault)) == len(fault) and acc != 0 and not acc >> k


def code_for(label, columns, k, N, witness=None):
    """The ``cssdist.code.v1`` document for one circuit."""
    n = len(columns)
    H = [m for m in wire_rows(columns, range(k, N)) if m]
    L = wire_rows(columns, range(k))
    hz = kernel(H + L, n)
    if any(bin(z & r).count("1") % 2 for z in hz for r in H + L):
        raise AssertionError(f"{label}: a kernel vector is not in the kernel")
    code = {"schema": "cssdist.code.v1", "name": label,
            "provenance": f"magic-state factory {label}: hx = check-wire rows, "
                          f"hz = basis of ker([H;L]); Z-sector distance = factory distance",
            "n": n, "hx": [support(h) for h in H], "hz": [support(z) for z in hz]}
    if witness:
        if not harmful(columns, k, witness):
            raise AssertionError(f"{label}: the witness is not a harmful accepted fault")
        code["witnesses"] = {"Z": [sorted(witness)]}
    return code


def encode(code):
    return json.dumps(code).encode()


def sha256(code):
    return hashlib.sha256(encode(code)).hexdigest()


def catalogue_rows():
    """Every row of both catalogue files, by label (large-file rows without columns)."""
    rows = {}
    for name in ("master_catalog.json", "master_catalog_large.json"):
        path = REPO / "master_catalog" / name
        for row in json.loads(path.read_text(encoding="utf-8"))["factories"]:
            rows[row["catalog_label"]] = row
    return rows


def columns_of(row):
    """The row's columns: stored, or built from its construction."""
    if row.get("columns") is not None:
        return row["columns"]
    import constructions as K
    return [list(c) for c in K.columns(row["construction"])]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("labels", nargs="+")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--witness", action="store_true",
                    help="supply the row's d_witness as a Z witness")
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = catalogue_rows()
    for label in args.labels:
        row = rows[label]
        witness = row["d_witness"] if args.witness else None
        code = code_for(label, columns_of(row), row["k"], row["N"], witness)
        (args.out / f"{label}.json").write_bytes(encode(code))
        print(f"{label} {sha256(code)} n={code['n']} hx={len(code['hx'])} hz={len(code['hz'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
