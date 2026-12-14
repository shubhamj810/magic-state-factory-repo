# Evidence for distances and error coefficients

The catalogue's own sweep proves a distance only up to the weight its budget
reaches: `d = 7` at small `n`, and less on long circuits. Where a row's
distance or its count `A_d` rests on more than that sweep, the evidence is in
one of these folders. The row names the file in `d_certified_evidence` or
`A_d_evidence`, and the verifier checks that the record there is bound to the
row's columns by their SHA-256.

| folder | what it holds |
|---|---|
| [`theorems/`](theorems/) | distances from the distance theorems of two families, whose hypotheses are checked on the stored columns |
| [`tropidist/`](tropidist/) | distances certified by the exact solver tropidist of Cheng, Guo and Pan, run on every row the sweep does not pin |
| [`qedist/`](qedist/) | second proofs of 46 distances and a fault on each of the 33 open rows, from the exact solver QEDist-RS of J. Y. Lee and T. H. Yang, run on Zaratan on 14 December 2026 |
| [`zaratan/`](zaratan/) | distances from runs of tropidist and a meet-in-the-middle sweep on the UMD cluster Zaratan, 6 November 2026 |
| [`round1/`](round1/) | distances and counts for the circuits of the first research round, 6 to 7 November 2026 |
| [`round2/`](round2/) | distances and counts from the second research round, 6 to 7 November 2026 |
| [`round6/`](round6/) | counts by two programs on rows with `127 <= n < 500`, from the round-6 search of 9 November 2026 |

In each folder, `evidence/` holds the research runs copied unchanged, and a
script (`assemble.py`, or `weighted.py` in `round2/`) writes the
`certificates.json` and `coefficients.json` (or `witnesses.json` in `qedist/`) the catalogue reads; `--check`
rebuilds them and compares. The copied evidence names these folders by their
paths before 8 December 2026 (`round1_certificates/` for `round1/`, and so on).
