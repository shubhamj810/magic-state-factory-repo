# Four pure-T factories at d = 4 and 5: [[85,3,5]], [[81,5,4]], [[84,6,4]], [[93,7,4]]

Contributors: Alessio Baldelli (a), Olai Å. Mostad (b, c), Hsuan-Yin Lin (b),
Eirik Rosnes (b) and Massimo Battaglioni (a).
(a) Università Politecnica delle Marche, Ancona, Italy; (b) Simula UiB, Bergen,
Norway; (c) University of Bergen, Norway.

Submission to the community contributions of the magic-state factory catalogue
(arXiv:2610.06535; GitHub shubhamj810/magic-state-factory-repo, compared with
`master_catalog.json` and `master_catalog_large.json` at commit 7f73816).

## Comparison

Pure-T entries only. The third column is the shortest entry with at least the
same k and d. N is the number of wires, gamma = log(n/k)/log d.

| factory | N | shortest in the catalogue | its N | gamma | its gamma |
|---|---:|---|---:|---:|---:|
| **[[85,3,5]]** | 16 | [[91,3,5]] | 20 | 2.078 | 2.120 |
| **[[81,5,4]]** | 17 | [[85,5,4]] | 15 | 2.009 | 2.044 |
| **[[84,6,4]]** | 19 | [[103,6,4]] | 21 | 1.904 | 2.051 |
| **[[93,7,4]]** | 22 | [[112,7,4]] | 19 | 1.866 | 2.000 |

These are improvements in n at fixed k and d, not in gamma overall: the
catalogue has lower gamma at larger n. No minimality of n is claimed.

## Construction

Each factory is a triorthogonal code obtained by puncturing a parent code of
length n + k at k coordinates, which become the outputs. The parent contains the
all-one word, and all its row weights and overlaps of two and three rows are
even. With a prescribed automorphism group, choosing the parent is an integer
linear program over the orbits of column types. Choosing the k punctures is a
second integer linear program: a puncture set P gives d_Z >= d if and only if
every dual word w of the parent has at most max(0, |w| - d) of its points in P.
For [[85,3,5]] a single joint program was used. The formulation extends the one
of arXiv:2605.24519. Most of the groups were read off codes found first by a
random search over symmetric codes.

`catalogue_input.json` gives each generator matrix: k logical rows (odd weight),
then the stabiliser rows (even weight).

## Distance (exact)

* All sets of fewer than d columns were checked: none supports a Z-logical.
* `distance_witnesses.json` gives a Z-logical of weight d for each factory, as
  0-based column indices of the matrix in `catalogue_input.json`.
* The minimum weight of an X-logical is 21, 20, 20 and 21, in the order above.
* [[85,3,5]] is degenerate: it has 112 Z-stabilisers of weight 4.

## Local check

`community_contributions/check_submission.py` at commit 7f73816, run on
`catalogue_input.json`, gives `accepted` for all four, with d = 5, 4, 4, 4.
