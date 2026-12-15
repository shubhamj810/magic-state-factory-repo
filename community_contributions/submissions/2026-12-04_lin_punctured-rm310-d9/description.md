# A punctured RM(3,10) factory at d = 9: [[974,50,9]]

Submission to the community contributions of the magic-state factory catalogue
(arXiv:2610.06535; GitHub shubhamj810/magic-state-factory-repo, compared with
`master_catalog.json` and `master_catalog_large.json` at commit 7f73816).

**Revision of 2026-12-07.** The first version of this submission contained
[[979,45,9]] and [[1008,16,11]], and its comparison table had used only
`master_catalog.json`.
* [[1008,16,11]] is withdrawn: `master_catalog_large.json` already has
  [[700,16,11]], [[784,24,11]] and [[812,16,13]].
* [[979,45,9]] is replaced by [[974,50,9]], with smaller n and larger k.

## Comparison at d = 9

gamma = log(n/k)/log d; pure-T entries only.

| factory | n/k | gamma | source |
|---|---:|---:|---|
| **[[974,50,9]]** | **19.48** | **1.351** | this submission |
| [[756,32,9]] | 23.63 | 1.439 | catalogue, lowest gamma at d = 9 with n <= 1024 |
| [[1458,68,9]] | 21.44 | 1.395 | catalogue |
| [[1836,96,9]] | 19.13 | 1.343 | catalogue |
| [[4158,280,9]] | 14.85 | 1.228 | catalogue, lowest gamma at d = 9 |

So this is not the lowest gamma at d = 9: the catalogue has lower values at
larger n. No pure-T entry of the catalogue has n <= 974, k >= 50 and d >= 9.

## Construction

Parent: RM(3,10) on F_2^10 (1024 coordinates; 8-divisible, so the output is a
pure T on every output without Clifford corrections). The puncture set P has 50
points with independent degree-<=3 evaluation columns, and every affine 4-flat
(a weight-16 word of RM(6,10) = RM(3,10)^perp) holds at most 16 - 9 = 7 of them.
It was found by a ruin-and-recreate search: remove a few points at random,
refill under the 4-flat condition, and keep the result if |P| does not drop.
The condition is necessary for d_Z >= 9, not sufficient; the distance is proved
separately below.

k = |P| = 50 and n = 1024 - k = 974. `puncture_set.json` lists P, with a point
x of F_2^10 written as the integer sum x_i 2^i. `catalogue_input.json` gives the
generator matrix: 50 logical rows (restriction to P = unit vectors), then 126
stabiliser rows (vanishing on P). Columns are the unpunctured points in
increasing order. Triorthogonality was checked exactly over all pairs and
triples of rows.

## Distance (exact)

* **d_Z >= 9.** Every unpunctured point is mapped to its column in
  F_2^176 / span(columns of P), of dimension 126. A nonempty set e of points can
  support a Z-logical only if its image sums to zero. All sets with |e| <= 8
  were enumerated (|e| <= 3 directly; 4 <= |e| <= 8 by meet-in-the-middle with
  full comparison of the columns). No solution exists.
* **d_Z <= 9.** `distance_witnesses.json` gives the support of a weight-9
  Z-logical as 0-based column indices of the matrix in `catalogue_input.json`.
  It is the set of unpunctured points of an affine 4-flat holding 7 punctures.
  It was checked to be orthogonal to every stabiliser row and to overlap some
  logical rows oddly.

## Local check

`community_contributions/check_submission.py` at commit 7f73816, run on
`catalogue_input.json`, gives `accepted`, with the distance recorded as `>= 6`
because its sweep covers weights 1–5 at this length.
