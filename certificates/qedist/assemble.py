#!/usr/bin/env python3
"""Write `certificates.json` and `witnesses.json` from the QEDist-RS runs in `evidence/`.

    python certificates/qedist/assemble.py            # write both files
    python certificates/qedist/assemble.py --check    # compare with them

Three kinds of run, each listed in ``evidence/<kind>/runs.jsonl`` with the
QEDist-RS output beside it as ``<label>.json``:

* ``second``: rows whose distance this catalogue already proves, run with
  ``--cutoff d-1`` and the row's own fault of weight ``d`` supplied.  A complete
  exclusion through ``d-1`` is a second, independent proof of ``d``; it becomes
  a record of `certificates.json` with ``lower_bound = d``.
* ``upper``: the open rows, run briefly; the harmful fault QEDist-RS finds while
  preparing its search is an upper bound, recorded in `witnesses.json`.
* ``controls``: rows with check wires deleted (`controls.py`), whose exact
  distance the catalogue's own sweep pinned; QEDist-RS ran blind (``--exact``)
  and must return that distance on every one.

For every run this script rebuilds the QEDist input from the stored columns
(`convert.py`) and requires the SHA-256 recorded when it ran, and it re-checks
every fault QEDist-RS reports by the XOR of the columns.  A run that did not
finish, or whose output is not a complete Z-sector exclusion at the requested
cutoff by solver 1.0.0, gives no record.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import convert as CV                                             # noqa: E402
import controls as CT                                            # noqa: E402

sys.path.insert(0, str(CV.REPO / "master_catalog"))
import constructions as K                                        # noqa: E402

EV = HERE / "evidence"
CERTS = HERE / "certificates.json"
WITNESSES = HERE / "witnesses.json"
VERSION = "1.0.0"
TOOL = ("QEDist-RS 1.0.0, the Rust solver of QEDist (J. Y. Lee, arXiv:2611.21709; "
        "github.com/yeon-lee/QEDist), run here on the CSS form of the circuit "
        "written by certificates/qedist/convert.py")


def jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def finished(result, cutoff):
    """Whether ``result`` is a complete Z-sector exclusion through ``cutoff``."""
    return (result.get("solver_version") == VERSION and result.get("sector") == "z"
            and result.get("distance_scope") == "z"
            and result.get("coverage_scope") == "full"
            and result.get("last_excluded_cutoff") == cutoff
            and result.get("distance_lower_bound") == cutoff + 1)


def runs(kind):
    """``(run, result)`` for each run of one kind, the last run of a label winning."""
    folder = EV / kind
    if not (folder / "runs.jsonl").exists():
        return []
    latest = {}
    for run in jsonl(folder / "runs.jsonl"):
        latest[run["label"]] = run
    out = []
    for label, run in latest.items():
        path = folder / f"{label}.json"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        out.append((run, json.loads(text) if text.strip() else None))
    return out


def cutoff_of(run):
    words = run["args"].split()
    return int(words[words.index("--cutoff") + 1]) if "--cutoff" in words else None


def assemble():
    rows = CV.catalogue_rows()
    certs, witnesses, summary = [], [], {}

    # second proofs of exact rows
    done = 0
    for run, result in runs("second"):
        row = rows[run["label"]]
        columns = CV.columns_of(row)
        code = CV.code_for(row["catalog_label"], columns, row["k"], row["N"], row["d_witness"])
        if CV.sha256(code) != run["input_sha256"]:
            raise AssertionError(f"{run['label']}: the input QEDist-RS ran on is not "
                                 f"the one these columns give")
        cutoff = cutoff_of(run)
        if cutoff != row["d"] - 1 or result is None or not finished(result, cutoff):
            continue
        witness = result.get("witness")
        if not witness or len(witness) != row["d"] or not CV.harmful(columns, row["k"], witness):
            raise AssertionError(f"{run['label']}: the reported fault is not a harmful "
                                 f"accepted fault of weight d")
        certs.append({"label": row["catalog_label"], "n": row["n"], "k": row["k"],
                      "N": row["N"], "columns_sha256": K.digest(columns),
                      "lower_bound": cutoff + 1, "witness": sorted(witness),
                      "input_sha256": run["input_sha256"],
                      "seconds": round(result["wall_s"], 1), "date": run["date"][:10]})
        done += 1
    summary["second"] = {"runs": len(runs("second")), "exclusions": done}

    # upper bounds on open rows
    for run, result in runs("upper"):
        row = rows[run["label"]]
        columns = CV.columns_of(row)
        code = CV.code_for(row["catalog_label"], columns, row["k"], row["N"])
        if CV.sha256(code) != run["input_sha256"]:
            raise AssertionError(f"{run['label']}: the input QEDist-RS ran on is not "
                                 f"the one these columns give")
        witness = (result or {}).get("witness")
        if not witness or (result or {}).get("solver_version") != VERSION:
            continue
        if not CV.harmful(columns, row["k"], witness):
            raise AssertionError(f"{run['label']}: the reported fault is not a harmful "
                                 f"accepted fault")
        witnesses.append({"label": row["catalog_label"], "n": row["n"], "k": row["k"],
                          "N": row["N"], "columns_sha256": K.digest(columns),
                          "weight": len(witness), "witness": sorted(witness),
                          "input_sha256": run["input_sha256"], "date": run["date"][:10]})
    summary["upper"] = {"runs": len(runs("upper")), "witnesses": len(witnesses)}

    # controls
    truth = json.loads((EV / "controls" / "truth.json").read_text(encoding="utf-8")) \
        if (EV / "controls" / "truth.json").exists() else {}
    agree = 0
    for run, result in runs("controls"):
        t = truth[run["label"]]
        base = rows[t["base"]]
        cols, n_wires = CT.variant_columns(CV.columns_of(base), base["k"], base["N"],
                                           set(t["dropped_wires"]))
        code = CV.code_for(run["label"], cols, base["k"], n_wires)
        if CV.sha256(code) != run["input_sha256"] or t["input_sha256"] != run["input_sha256"]:
            raise AssertionError(f"{run['label']}: the control input is not the one "
                                 f"its deleted wires give")
        if not CV.harmful(cols, base["k"], t["witness"]) or len(t["witness"]) != t["d"]:
            raise AssertionError(f"{run['label']}: the sweep's witness does not check")
        if result is None or result.get("exact_distance") != t["d"]:
            raise AssertionError(f"{run['label']}: QEDist-RS gives "
                                 f"{None if result is None else result.get('exact_distance')}, "
                                 f"the catalogue's sweep {t['d']}")
        if not CV.harmful(cols, base["k"], result["witness"]) \
                or len(result["witness"]) != t["d"]:
            raise AssertionError(f"{run['label']}: QEDist-RS's fault does not check")
        agree += 1
    if agree != len(truth):
        raise AssertionError(f"{len(truth) - agree} control(s) have no QEDist-RS run")
    summary["controls"] = {"variants": len(truth), "agree": agree,
                           "from_rows": len({t["base"] for t in truth.values()})}
    certs.sort(key=lambda r: (r["n"], r["label"]))
    witnesses.sort(key=lambda r: (r["n"], r["label"]))
    return certs, witnesses, summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    certs, witnesses, summary = assemble()
    about = ("QEDist-RS runs on the CSS form of each circuit (certificates/qedist/"
             "convert.py), each input rebuilt from the stored columns and matched "
             "to its recorded SHA-256. Written by certificates/qedist/assemble.py.")
    texts = {
        CERTS: json.dumps({
            "about": about + " lower_bound: QEDist-RS excluded every harmful fault "
                             "below it; witness: the row's fault at that weight.",
            "method": "exhaustive search", "tool": TOOL,
            "validation": summary, "records": certs}, indent=1) + "\n",
        WITNESSES: json.dumps({
            "about": about + " Each record is a harmful accepted fault on a row whose "
                             "distance is open, re-checked here by the XOR of its "
                             "columns: an upper bound on the distance.",
            "tool": TOOL, "records": witnesses}, indent=1) + "\n",
    }
    if args.check:
        stale = [p.name for p, t in texts.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != t]
        if stale:
            raise SystemExit(f"out of date: {', '.join(stale)}")
        print("certificates.json and witnesses.json are up to date")
        return 0
    for p, t in texts.items():
        p.write_text(t, encoding="utf-8")
    print(f"wrote {len(certs)} lower bounds and {len(witnesses)} witnesses; {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
