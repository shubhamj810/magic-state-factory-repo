# Distances checked by QEDist-RS

QEDist is the distance solver of J. Y. Lee ("QEDist: Practical Exact Distance
Certification for Stabilizer Codes",
[arXiv:2611.21709](https://arxiv.org/abs/2611.21709);
[github.com/yeon-lee/QEDist](https://github.com/yeon-lee/QEDist)), and
QEDist-RS is its Rust solver for CSS codes, written by T. H. Yang. It computes
the distance of a CSS code by an exhaustive search over the supports of logical
operators, with symmetry reduction and a family of pruning bounds, and reports a
completed exclusion through a cutoff together with a logical operator it has
checked. This folder holds its runs on the catalogue, made on the UMD cluster
Zaratan on 14 December 2026.

## The conversion

A factory's distance is the least number of rotations whose faults, taken
together, flip no check wire and some output wire. [`convert.py`](convert.py)
writes a row as a CSS code with that distance in its Z sector. The X checks
`hx` are the check-wire rows (wires `k` to `N-1`, one column per rotation in the
row's stored order), and the Z checks `hz` are a basis of the kernel of the
check and output rows together. A Z logical operator is then a set of columns
that clears every check wire and is not in that kernel, which means it flips an
output. QEDist-RS runs with `--sector z`; the X sector is a different quantity
and is never used. The input depends only on the row, so
[`assemble.py`](assemble.py) rebuilds each one and compares its SHA-256 with
the hash recorded when QEDist-RS ran.

## How it was run

QEDist was checked out at commit `dd6a78c` (version 1.0.0) and `qedist-cli` was
built on Zaratan with `cargo build --release --locked` and
`RUSTFLAGS="-C target-cpu=native"` (binary SHA-256 `7efb6b66…`, recorded in
full in every run). Every run used `--protocol w30-auto --sector z --threads 16`
on one AMD EPYC 7763 node. Each line of `evidence/*/runs.jsonl` gives the full
arguments, the input hash, the QEDist commit, the binary hash, the host and the
date, and QEDist-RS's JSON output for that row is beside it.

- **`evidence/second/`**: the 142 rows whose exact distance rested on one
  certificate. Each ran with `--cutoff d-1` and the row's own fault of weight
  `d` supplied, for 120 s, and the nine that had made progress ran again for up
  to an hour. QEDist-RS excluded every lighter fault on 46 of them, in 0.1 to
  510 s: 29 of the 34 rows certified by mitml, all 6 certified by tropidist, and
  11 of the 76 certified by a distance theorem. On the other 96 (5 mitml rows,
  65 theorem rows and the 26 transversal-T codes) the search did not finish.
  Its cost grows with both the distance and the weight of the check rows: the
  heaviest check rows on a finished row weigh 1,024 (`1683.365.4.a`, `d = 4`),
  and on the unfinished rows they weigh 188 to 4,096 at `d` from 7 to 31.
- **`evidence/upper/`**: the 33 rows whose distance is open. Each ran with
  `--exact` for 120 s. QEDist-RS excluded faults only through weight 4, below
  the proved floors of 13 to 40, but on each row it found a harmful fault that
  it checked.
- **`evidence/controls/`**: a test of the solver on circuits with the same
  structure and a known answer. [`controls.py`](controls.py) deleted one to four
  random check wires from 29 of the main-file rows above, giving 85 circuits
  whose exact distance (2 to 7) the catalogue's own sweep
  `faultcore.distance_report` pinned. QEDist-RS ran on them blind with
  `--exact` and returned that distance on all 85.

## What the files hold

[`assemble.py`](assemble.py) reads the evidence and writes two files; `--check`
rebuilds them and compares. It rebuilds every input from the stored columns,
re-checks every fault QEDist-RS reports by the XOR of its columns, and accepts
an exclusion only when the output is a complete Z-sector exclusion at the
requested cutoff by solver version 1.0.0.

- [`certificates.json`](certificates.json) has one record per completed
  exclusion, with `lower_bound = d` and the row's fault of weight `d`, bound to
  the row by the SHA-256 of its columns. A row cites it as a second entry of
  `d_certified_evidence`, beside the certificate it already had.
- [`witnesses.json`](witnesses.json) has one harmful fault for each open row,
  an upper bound on its distance.

[`../../master_catalog/migrations/qedist_certificates_2026_12_14.py`](../../master_catalog/migrations/qedist_certificates_2026_12_14.py)
writes both into the catalogue. No row's `d` or label changes.

## Licence

The QEDist Python package is under the MIT licence. QEDist-RS is under the
QEDist Research License 1.0, which permits noncommercial research use and
claims no rights in the distance certificates it produces. This folder holds
QEDist-RS's outputs and this repository's own scripts, not QEDist code.
