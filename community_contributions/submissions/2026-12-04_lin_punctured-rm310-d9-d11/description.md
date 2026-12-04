# Two punctured RM(3,10) factories at d = 9 and d = 11

Submission to the community contributions of the magic-state factory catalogue
(arXiv:2610.06535; GitHub shubhamj810/magic-state-factory-repo, checked against
commit 7f73816).

| factory | n/k | gamma = log(n/k)/log d | gate | best pure-T entry at the same d in the catalogue at 7f73816 |
|---|---:|---:|---|---|
| [[979,45,9]] | 21.76 | 1.402 | T^{⊗45} | [[756,32,9]], gamma 1.439 |
| [[1008,16,11]] | 63.00 | 1.728 | T^{⊗16} | [[410,2,11]], gamma 2.220 |

## Construction

Parent: RM(3,10) on F_2^10 (1024 coordinates; 8-divisible, so the output is a
pure T on every output without Clifford corrections). Puncture set P, chosen
greedily in a random order: a point is kept if its degree-<=3 evaluation column
is independent of those already chosen and every affine 4-flat (a weight-16
word of RM(6,10) = RM(3,10)^perp) still contains at most 16 - d punctures.
k = |P|, n = 1024 - k. `catalogue_input.json` gives each factory in
generator-matrix form: k logical rows (restriction to P = unit vectors), then
176 - k stabiliser rows (vanishing on P). Triorthogonality was checked exactly
over all pairs and triples of rows.

## Distance (both exact)

* **[[1008,16,11]].** Every 3-flat holds at most 4 punctures and every 4-flat at
  most 5. By Kasami–Tokura, the RM(6,10) words of weight below 32 have weight
  16, 24, 28 or 30; weight-24 and weight-30 words are symmetric differences of
  two 4-flats. A Z-logical is u \ P for some u in RM(6,10) meeting P, so its
  weight is at least min(16-5, 24-10, 28-16, 30-10, 32-16) = 11. A weight-11
  logical exists (found with dist-m4ri and verified directly), so d_Z = 11.
* **[[979,45,9]].** Exhaustive search: every unpunctured point is mapped to its
  column in F_2^176 / span(columns of P) (dimension 131); a set e of points is a
  Z-logical iff its image sums to zero. All sets with |e| <= 8 were enumerated
  (|e| <= 3 directly; 4 <= |e| <= 8 by meet-in-the-middle with full 192-bit
  comparison). No solution exists, so d_Z >= 9. Fifty weight-9 logicals were
  found and verified, so d_Z = 9. The search was validated by planting a
  weight-8 logical with one extra puncture, which it found.

## Remark on k at d = 11

If every affine 4-flat of F_2^10 contains at most five points of P, then
|P| <= 16. (The columns (1, x), x in P, have a kernel code of minimum distance
at least 8; a [17, >=6, >=8] binary code does not exist.) So every puncturing of
RM(3,10) with d_Z >= 11 has k <= 16, and [[1008,16,11]] attains it. The
downset punctures of Hastings–Haah / Wills give at most k = 11 here
([[1013,11,11]]).

## Distance witnesses and local check

`distance_witnesses.json` gives, for each factory, the support of one
minimum-weight Z-logical as 0-based column indices of the matrices in
`catalogue_input.json` (weight 9 and weight 11). Each is the set of
unpunctured points of an affine 4-flat holding 16 - d punctures; each was
checked to be orthogonal to every stabiliser row and to overlap some logical
rows oddly. These pin the upper bounds d <= 9 and d <= 11; the lower bounds are
the proofs above.

Running `community_contributions/check_submission.py` (repository commit
7f73816) on a copy of `catalogue_input.json` with test credit fields gives
`accepted` for both protocols, with distance recorded as `>= 6` (weights 1–5
swept), in 11 minutes.
