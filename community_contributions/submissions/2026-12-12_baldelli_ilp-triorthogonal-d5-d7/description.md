# Five pure-T triorthogonal factories from orbit-reduced integer linear programs

Contributors: Alessio Baldelli and Massimo Battaglioni (Università Politecnica delle Marche, Ancona, Italy), Olai Å. Mostad (Simula UiB and University of Bergen, Norway), Hsuan-Yin Lin and Eirik Rosnes (Simula UiB, Bergen, Norway). Terms: CC BY 4.0.

Each factory below is shorter than every pure-T entry with at least the same `k` and `d` in `master_catalog.json` and `master_catalog_large.json` at commit 46e5065. No minimality of `n` is claimed.

| factory | shortest catalogue entry with k' >= k, d' >= d | gamma | its gamma | d_0 | group used by the ILP | steps after the ILP |
|---|---|---:|---:|---|---|---|
| **[[187,3,7]]** | [[205,3,7]] | 2.124 | 2.171 | 4 (degenerate) | **generated at random in advance** (order 9; 3 of 856 ILPs feasible) | Golay [[23,1,7]] doubling of the three outputs of the ILP base (n = 49) |
| **[[150,2,7]]** | [[154,2,7]] | 2.219 | 2.232 | 4 (degenerate) | **generated at random in advance** (orders 147, 441, 1029), but its type was chosen after a known code had been seen | Golay doubling of the two outputs of the ILP base (n = 58) |
| **[[62,2,5]]** | [[70,2,5]] | 2.134 | 2.209 | 4 (degenerate) | read off a code found first by a random symmetric search with contraction | none: the ILP returns the code |
| **[[83,3,5]]** | [[91,3,5]] | 2.063 | 2.120 | 4 (degenerate) | read off a code found first by a random symmetric search with contraction | none: the ILP returns the code |
| **[[146,2,7]]** | [[154,2,7]] | 2.205 | 2.232 | 4 (degenerate) | read off a known [[62,2,5]] base (a subgroup of its automorphism group) | Golay doubling of the two outputs, then four paired-column contractions |

gamma = log(n/k) / log(d).

## The integer linear program

The codes are punctured triorthogonal codes (Haah–Hastings, Nezami–Haah). A parent is a set X of L points of F_2^m, with one column (1, x) per point; k of the points are outputs and the code lives on the other n = L - k points.

* Variables: one binary variable per orbit of a prescribed group acting on F_2^m.
* Triorthogonality: every monomial of degree at most 3 sums to an even number over X (parity constraints with integer slack).
* Distance: every set of parent columns that sums to zero and contains an output must contain at least `d` non-output columns; these sets are excluded by clauses, added lazily.
* Length: |X| = L.

This extends the formulation of arXiv:2605.24519 from k = 1 to k >= 2. For [[187,3,7]] and [[150,2,7]] the ILP gives a base code whose outputs are then doubled with the Golay [[23,1,7]] code; the base alone has distance below 7. Golay doubling and paired-column contraction are operations already used to build catalogue entries.

**What is and is not claimed.** Only [[187,3,7]] and [[150,2,7]] were found with a group generated at random before the search, and for [[150,2,7]] the type of group was chosen after a known code had been seen. For [[62,2,5]], [[83,3,5]] and [[146,2,7]] the code was first found by a random symmetric search with contraction, and the ILP recovers it once a group read off that code is prescribed.

## Files

* `catalogue_input.json`: the factories in generator-matrix form; the first `q` rows are logical.
* `distance_witnesses.json`: for each factory, a Z-logical of weight exactly `d` (support, 0-based columns, and the logical rows it anticommutes with).

## Distance and degeneracy

The Z-distance is exact: no Z-logical has weight below `d` (exhaustive check for d = 5; for d = 7 an exhaustive search over all column sets of weight below 7 that sum to zero in the parity checks), and `distance_witnesses.json` gives one of weight `d`. The X-distance is at least the Z-distance.

All five are degenerate: the smallest nonzero Z-stabiliser weight is d_0 = 4 < d.
