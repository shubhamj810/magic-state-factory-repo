# Borrowed Identities: distance-2 factories at every Clifford level

This folder imports the factory catalogue of

> S. Singh, C. Gidney and C. Jones, **"Borrowed Identities: Malleable
> Distillation Factories and a Unified Numerical Search,"**
> [arXiv:2606.28518](https://arxiv.org/abs/2606.28518) (2026),

from its code and data repository,
[`shraggy/Magic_state_factory_search`](https://github.com/shraggy/Magic_state_factory_search)
(S. Singh), at commit `cae49828ed9ab9c1079c7cdf66c5bd337b027515`. The searches,
the theory and every factory listed here are theirs. **If you use these circuits,
cite the paper.** If you use the code, cite the repository too:

```bibtex
@misc{singh2026borrowed,
  title         = {Borrowed Identities: Malleable Distillation Factories and a Unified Numerical Search},
  author        = {Singh, Shraddha and Gidney, Craig and Jones, Cody},
  year          = {2026},
  eprint        = {2606.28518},
  archiveprefix = {arXiv},
  primaryclass  = {quant-ph},
  doi           = {10.48550/arXiv.2606.28518}
}
@misc{singh2026search,
  title        = {Magic State Factory Search},
  author       = {Singh, Shraddha},
  year         = {2026},
  howpublished = {\url{https://github.com/shraggy/Magic_state_factory_search}},
  note         = {Code and data for arXiv:2606.28518; commit cae4982}
}
```

What this repository adds is bookkeeping. It rebuilds an explicit circuit for every
row, re-checks each one, and merges the level-3 circuits into the
[master catalogue](../../master_catalog/), credited to the paper wherever it was
the first to publish the class.

## What the upstream catalogue is

The paper's borrowed-identity condition asks only that a circuit of parity
rotations act as the identity on `|+>^n`. Removing the gates that touch only the
output qubits then leaves those qubits in a magic state, and every remaining gate
touches a check, so every single fault is detected: distance 2. The condition is
written for any level `l` of the Clifford hierarchy, with rotation angle
`pi/2^l`. Level 2 distils `S`-type states, level 3 `T`, `CS` and `CCZ`, and
level 4 `sqrt(T)` up to `CCCZ`.

Two searches produced the catalogue:

- **two-group**: circuits symmetric within the output block and within the check
  block, swept over `l = 2, 3, 4`, `k <= 7`, `n <= 11` circuit qubits and skip
  parameters `s_total, s_O <= 7`;
- **symmetry-free**: a chosen output block structure, with the check couplings
  solved for directly. It reaches mixed outputs such as one `CCZ` and one `CS`
  from one factory.

Their catalogue keeps one row per `(N, k, decomposition)`:

| level | rows | circuits rebuilt here |
|---|---:|---:|
| `l = 2` | 208 | 211 |
| `l = 3` | 182 | 185 |
| `l = 4` | 149 | 153 |

A row both searches found gets both circuits, which is why there are more
circuits than rows. The upstream
[`outputs/README.md`](upstream/outputs/README.md) describes the columns.
**Notation:** the paper writes `[[N, k, d]]` with `N` the number of input magic
states and `n` the number of circuit qubits. The master catalogue uses the
opposite letters: `n` inputs (columns) and `N` wires.

## Files

| path | what it is |
|---|---|
| [`upstream/`](upstream/) | a **byte-identical** copy of the upstream code, catalogues and READMEs (16 files, SHA-256 pinned in [`tests/`](tests/)) |
| [`export_circuits.py`](export_circuits.py) | rebuilds every row's circuit by running the upstream code on the row's parameters, checks it, measures its distance, and writes `circuits/` |
| [`circuits/circuits_l{2,3,4}.json`](circuits/) | one entry per circuit: the gates with their coefficients, the parameters that build it, the upstream row, and the measured distance with a witness |
| [`circuits/factories_l3.json`](circuits/factories_l3.json) | the level-3 circuits in the master catalogue's merge format, with regime, provenance and citations |
| [`tests/`](tests/) | the checks listed under [Verification](#verification) |

The copy in `upstream/` is the two searches
(`searches/Two_group.py`, `searches/symfree_search.py`), the
closed-form distance check (`searches/distance_check.py`), the classifier and
circuit exporter (`classification/`), the three catalogues
(`outputs/factory_catalogue_l{2,3,4}.csv`) and the four READMEs. The notebooks,
figures and raw sweep logs are not copied; they are in the upstream repository.

## How the circuits are rebuilt

`export_circuits.py` imports the upstream modules unmodified and, for each row:

- **two-group** (`n`, `s_total`, `s_O` given): `Two_group.build_gate_set`, the first
  valid sign assignment from `Two_group.find_valid_signs`, then removal of the
  output-only gate types. This is what `upstream/classification/export_circuit.py`
  does.
- **symmetry-free** (`parts` given): `symfree_search.solve_binding(parts, n - k, l)`.
- **both searches** (only the two-group parameters are printed): the symmetry-free
  circuit is rebuilt as `symfree_search.search` finds it. The output blocks are
  read off the row's `decomposition`, and the check register is the smallest one
  whose solution has distance 2 and a non-Clifford output.

A gate is stored as `[support, c]`. It is the paper's parity phase gate at angle
`c·pi/2^l`, which applies the phase `exp(2πi c/2^l)` to basis states of odd
parity on `support`, with `c` taken modulo `2^l`. Gates with odd `c` consume a
level-`l` magic state. `N` counts them. Gates with even `c` are lower-level
rotations, which the paper counts as free. Only the symmetry-free circuits have
them.

## Verification

Each circuit is checked before it is written, by code independent of the search
that built it:

- **its row**: the number of odd-`c` gates is the row's `N`, and the wire count
  is the row's `n`;
- **the borrowed-identity condition**: no monomial that touches a check wire
  carries genuine level-`l` phase;
- **the distance**: measured over the odd-`c` gates with the master catalogue's
  fault search ([`../../master_catalog/faultcore.py`](../../master_catalog/faultcore.py)).
  Every lighter fault is shown to be harmless, and an undetectable damaging fault
  of weight `d` is stored as the witness.

[`tests/`](tests/) re-checks the condition with a separate phase computation,
re-checks every witness, re-proves the absence below `d` by brute force on every
circuit with at most 40 magic gates, and pins the upstream files' hashes.
`export_circuits.py --check` rebuilds everything from the upstream code (about
half a minute) and fails if a committed file differs.

### Ten upstream distances are too high

The 508 rows printed at distance 2, and the 21 printed at distance 3, agree with
the measurement. Ten single-output rows print `d = 5` or `d = 7`, but each of
their circuits has distance exactly 3.

| level | upstream row | `[[N, k]]` (paper's notation) | printed `d` | measured `d` |
|---|---:|---|---:|---:|
| 2 | 5 | `[[15, 1]]` | 7 | 3 |
| 2 | 6 | `[[27, 1]]` | 5 | 3 |
| 2 | 11 | `[[63, 1]]` | 5 | 3 |
| 2 | 14 | `[[135, 1]]` | 5 | 3 |
| 2 | 17 | `[[271, 1]]` | 5 | 3 |
| 2 | 20 | `[[527, 1]]` | 5 | 3 |
| 3 | 9 | `[[135, 1]]` | 5 | 3 |
| 3 | 12 | `[[271, 1]]` | 5 | 3 |
| 3 | 15 | `[[527, 1]]` | 5 | 3 |
| 4 | 11 | `[[527, 1]]` | 5 | 3 |

In each, three gates cancel on every check and leave `Z` on the output: for
the level-3 `[[135, 1]]`, gates on qubits `{1}`, `{1,2,3,4,5}` and
`{0,2,3,4,5}`. This agrees with the paper itself, which says the distance of
these symmetric circuits saturates at 3 (its Sec. a and App. B). The circuits
store both values, `d` and `d_upstream`. The level-3 records carry no distance
claim for these three rows, and the master catalogue holds them at `d = 3`.

## What the master catalogue holds

The master catalogue is level 3 only, since its columns are `T` injections, so
the 185 level-3 circuits are merged. Levels 2 and 4 stay in this folder, with
explicit, verified circuits, for anyone who needs them.

A level-3 circuit becomes a catalogue record by keeping its odd-`c` gates as the
columns, outputs `0..k-1`. At level 3 the signs (`c = 1, 3, 5, 7`) and the
even-`c` rotations change the deposited state only by Clifford gates, which the
catalogue counts as free corrections, so the gate and the distance are
unchanged. Then [`../../master_catalog/migrations/distance_two_2026_10_07.py`](../../master_catalog/migrations/distance_two_2026_10_07.py)
opened the catalogue to distance 2 and merged them with the same verifier as
every other row:

| verdict | circuits | |
|---|---:|---|
| new class | 179 | 171 at `d = 2` and 8 at `d = 3` (`63`, `127`, `135`, `255`, `271`, `511`, `527` and `1023` inputs, one `T` output) |
| already held | 5 | `15.1.3.a` and `31.1.3.a`, and the symmetry-free twins of `8.3.2.a`, `12.2.2.a` and `14.2.2.a` |
| refused | 1 | the paper's `[[8, 4, 2]]`: its fourth output equals a combination of the other three modulo the checks, a pseudo-output in the catalogue's terms. The paper keeps it on purpose, for the correlated errors the extra qubit detects (its note [45]); the catalogue's one-fault-per-column model does not count those |

The same migration also merged the 19 distance-2 rows of this repository's own
[symmetry-SAT catalogue](../symmetry_sat_search/catalog/). Before, the `d ≥ 3`
floor kept them out. Ten are new classes and seven repeat a Borrowed Identities
class. The other two are not admitted as circuits (a redundant check wire, an
idle wire), but their classes are held through the Borrowed Identities
`[[12, 3, 2]]` circuits.

Every imported row has the regime `borrowed-identity search: two-group` or
`borrowed-identity search: symmetry-free`, `discovery: pre-existing`, and a
`sources` entry naming its circuit id in `circuits/circuits_l3.json`, the
upstream repository, the commit and the CSV row. The factory pages on the
[website](https://shubhamj810.github.io/magic-state-factory-repo/search.html?d=2)
show the same.

### Credit

A class these searches found is credited to the paper, unless an earlier work
published the same class (same inputs, outputs, distance and output gate up to a
CNOT frame). Then that work alone is credited, since the paper recovered the
class rather than introducing it. The paper is cited on 169 of the classes
this import holds. These are credited elsewhere:

| class | credited to | where |
|---|---|---|
| `14.2.2.a`, `20.4.2.a`, `26.6.2.a` (`T^⊗k`) | Bravyi & Haah (2012) | the `k = 2, 4, 6` members of the `[[3k+8, k, 2]]` family (paper, App. F.3a) |
| `8.3.2.a` (`CCZ`) | Bombín & Martin-Delgado (2007) | the `[[8,3,2]]` code, the paper's ref. [2]; the earliest of the three works the upstream repository cites for it, before the 8 `T` → `CCZ` factories of Jones (2013) and Eastin (2013) |
| `14.1.2.a` (`T`) | Litinski (2019) | cited by the upstream repository (`outputs/literature_refs.json` at `4627014`); the paper's ref. [28] |
| `20.3.2.a` (`T⊗CS`) | Nezami & Haah (2022) | cited by the upstream repository for `[[20,3,2]]` on 6 wires |
| `18.4.2.a` (`CS01·CS02·CS13`) | Campbell & Howard (2017) | cited by the upstream repository for `[[18,4,2]]` on 6 wires |
| `20.4.2.b` (`CCZ⊗T`) | Bravyi & Haah (2012) | cited by the upstream repository for `[[20,4,2]]` on 7 wires |
| `12.2.2.a` (`CS`) | Webster, Quintavalle & Bartlett (2023) | the paper's ref. [33] |
| `14.6.2.a` (`CCZ⊗CCZ`) | Campbell & Howard (2017) | their Example IV.2, the `N = 2` member of their `6N + 2` Toffoli family |
| `18.4.2.b` (`CS⊗CS`) | Campbell & Howard (2017) | their Example IV.3: 18 `T` states for two `CS` gates, output error `45ε²` |
| `15.1.3.a` (`T`) | Bravyi & Kitaev (2005) | the 15-to-1, a Pareto point of the length-54 classification |

One held class keeps the paper alongside other credit. `31.1.3.a` is credited to
the length-54 classification and the symmetry-and-AI report, as every class in
that window is. Both are later than the paper, which states `[[31, 1, 3]]` in
its catalogue, so the paper is credited there too.

Two of these attributions go beyond the paper's own reference list:

- **The Jones paper for the 8-`T` Toffoli factory** is *Low-overhead
  constructions for the fault-tolerant Toffoli gate*, Phys. Rev. A 87, 022328
  (2013); its arXiv version, 1212.5069, is titled *Novel constructions for the
  fault-tolerant Toffoli gate*. That is the paper Eastin's and Campbell–Howard's
  papers cite for it. The Borrowed Identities paper's ref. [48] points instead to Jones's
  later composite-Toffoli paper (Phys. Rev. A 87, 052334), which uses 64 `T`
  gates.
- **`[[18, 4, 2]]`.** The paper presents it as the first new member of its
  `T`-to-`CS` family `[[6m+6, 2m, 2]]`. Campbell and Howard's Example IV.3
  already prints an 18-`T`-state, distance-2 protocol for two `CS` gates, the
  same class, so the class is credited to them. For three `CS` gates their general count
  (their Eq. 121, `7N + 5` for odd `N`) is 26 inputs, so `[[24, 6, 2]]`
  (`m = 3`) is credited to the paper alone.

Separately, Campbell and Howard's Example IV.4 (12 `T` states for two `CCZ`s
sharing a qubit, distance 2) is the class of the symmetry-SAT row `12.5.2.a`,
which is credited to them.

Nezami and Haah (2022) list distance-2 triorthogonal codes with `n + k ≤ 38`
only implicitly, as distances of descendants in their Table II. The ones they
name are the first three Bravyi–Haah codes. Their credit on the two
`[[20,3,2]]` classes follows the upstream repository's attribution (see the
next section), not a code printed in their paper.

## The unified search (October 2026)

On 24 to 26 October 2026 the upstream repository replaced the three
catalogues above with the output of one unified distance-2 search, at commit
`46270145`. That commit is copied, byte for byte, into
[`upstream_unified/`](upstream_unified/), and
[`export_unified.py`](export_unified.py) rebuilds an explicit circuit for every
level-3 row of three of its tables:

| table | level-3 rows | circuits here |
|---|---:|---:|
| `outputs/all_factories.csv`: every distinct factory of the two-group, gluing, Clifford-padding and SAT stages | 562 | 562 |
| `outputs/large_sweep.csv`: the two-group stage up to 16 circuit qubits, rows with `n <= 4095` | 368 | 212 new, the rest repeat a circuit above |
| `outputs/l3_k78_targets.csv`: gluing for every target on `k = 7, 8` outputs | 18 | 18 |

The two-group, gluing and padding rows come out of `unified_search.run`,
unmodified, with the parameters the upstream README gives. The run writes a
Quirk link per row from the row's gates, and its `quirk_url` hook is pointed at
a recorder for the run, which is how the gates are kept. Every row the run
writes is the published row, field for field. The three SAT rows need z3, so
their circuits are read back from the published Quirk links. A link draws the
factory's rotations and then the Clifford corrections, with the same kind of
gate, so the exporter regenerates the link with the upstream `quirk_url` for
every possible split and keeps those that reproduce it character for
character. They differ only in even-coefficient rotations, which are Clifford.
The large-sweep and `k = 7, 8` rows are rebuilt with the functions
`large_sweep.py` and `large_k_sweep.py` call.

Each circuit is checked as before: wire count, number of odd-coefficient
rotations, the borrowed-identity condition, the gate against the row's `raw`
column, and the distance measured by the catalogue's fault search. All 792
pass. The error coefficient `A_d` of each is counted as well. On the seven
level-3 targets of the upstream `outputs/error_coefficients.json` it equals
their coefficient `c` exactly: 22, 84, 49, 61, 55, 86 and 139.

**The longest circuits.** The large-sweep rows above `n = 4095`, 127 of them
up to `n = 65534`, would take `master_catalog.json` to about 99 MB, at
GitHub's 100 MB hard limit on a file and twice its recommended 50 MB. `export_unified.py` checks each of them in the same way, on
the circuit the upstream code builds, and writes it as the two-group
construction that rebuilds it (`circuits/unified_l3_large.json` and
`circuits/factories_unified_l3_large.json`). They are in the master
catalogue's large file,
[`../../master_catalog/master_catalog_large.json`](../../master_catalog/master_catalog_large.json),
merged by
[`../../master_catalog/migrations/borrowed_identities_large_2026_10_26.py`](../../master_catalog/migrations/borrowed_identities_large_2026_10_26.py):
127 new classes, credited to the paper. Levels 2 and 4 are outside the
catalogue, as before.

**In the master catalogue.**
[`../../master_catalog/migrations/borrowed_identities_unified_2026_10_26.py`](../../master_catalog/migrations/borrowed_identities_unified_2026_10_26.py)
merged the 792 circuits:

| verdict | circuits | |
|---|---:|---|
| new class | 250 | 30 from `all_factories.csv`, 202 from the large sweep, 18 at `k = 7, 8` |
| already held | 187 | |
| refused | 355 | pseudo-outputs: the 351 Clifford-padding circuits, whose added outputs are XORs of the others, and four more, among them the `[[8,4,2]]` refused before |

Each new class is credited to the paper, unless the upstream table's
`reference` column names earlier work for its row; then the earliest work it
names is credited alone. The column follows `outputs/literature_refs.json`,
which keys a reference by `(l, k, n, N)`, so it marks every gate of those
parameters. The works it names are identified from the paper's bibliography:
Litinski (2019) is *Magic state distillation: not as costly as you think*,
Quantum 3, 205, and Bombín and Martin-Delgado (2007) is Phys. Rev. B 75,
075103, the paper's ref. [2] for the `[[8,3,2]]` code. One new class takes
such credit, `20.3.2.c` (`T⊗T⊗T`, Nezami & Haah (2022)); held classes the
column names take the earliest of their old credit and the column's, which
changes the five rows in the table above. Every other held class keeps
exactly the credit it had: the unified tables appeared in October 2026, after
every work those classes credit.

## The larger unified search (October 2026)

On 27 and 28 October 2026 the upstream repository ran the two-group and
gluing stages of the unified search over a larger range, `k <= 12` outputs
and `N <= 18` circuit wires, without Clifford padding or SAT. Commit
`ae9fbf8` is copied, byte for byte, into
[`upstream_large_unified/`](upstream_large_unified/) (15 files). Its level-3
table, `outputs/large_unified_factories_l3.csv`, has 1,291 rows: 1,242
two-group and 49 gluing. All of them are rebuilt by
[`export_large_unified.py`](export_large_unified.py) with
`merge_large_unified.regenerate_circuit`, the function the upstream README
gives for regenerating a row, run unmodified: the 1,254 at distance 2, and 37
single-output two-group rows at distance 3 or more. The table gives 12 of
those 37 a distance of 3 and the other 25 only the floor `>=3`.

`outputs/large_unified_l3_circuits.txt.zip` stores the gates of every gluing
row and of every two-group row on at most 14 wires, 544 of the distance-2
rows; each rebuilt circuit must equal its stored one. Every circuit is then
checked by [`rowcheck.py`](rowcheck.py), the checks `export_unified.py` makes,
moved there so both exporters share them: wire count, number of
odd-coefficient rotations, the borrowed-identity condition, the gate against
the row's `raw` column, and the distance measured by the catalogue's fault
search. On 689 rows `raw` gives only the number of terms (`10\ \text{terms}`),
and there the number of monomials is compared. Where the table gives a
floor, the measured distance must be exact and at least the floor. All 1,291
pass, and `A_d` is counted for each. Every one of the 37 has exactly `d = 3`.
A two-group circuit is written as its construction with the SHA-256 of its
columns, after checking that the construction builds exactly the circuit the
upstream code builds. A gluing circuit is written as its gates. The distance-2
rows are in [`circuits/large_unified_l3.json`](circuits/large_unified_l3.json)
and the others in
[`circuits/large_unified_l3_d3.json`](circuits/large_unified_l3_d3.json).

**In the master catalogue.**
[`../../master_catalog/migrations/borrowed_identities_large_unified_2026_10_28.py`](../../master_catalog/migrations/borrowed_identities_large_unified_2026_10_28.py)
merged the 1,254 circuits:

| verdict | circuits | |
|---|---:|---|
| new class | 684 | 12 gluing and 202 two-group circuits of at most 1,023 rotations, stored as columns in `master_catalog.json`; 470 longer two-group circuits, up to `n = 262142`, stored as their construction in `master_catalog_large.json` |
| already held | 559 | |
| refused | 11 | pseudo-outputs, all two-group with `k = 4, 6, 10` or `12` outputs, among them the `[[8,4,2]]` refused before |

The columns of the two-group circuits up to 4,095 rotations, the bound used
for the October 26 import, would have taken `master_catalog.json` past 50 MB,
so this import stores columns only up to 1,023. New classes are credited to
the paper. This table has no `reference` column, and every held class keeps
exactly the credit it had.

[`../../master_catalog/migrations/borrowed_identities_large_unified_d3_2026_10_28.py`](../../master_catalog/migrations/borrowed_identities_large_unified_d3_2026_10_28.py)
merged the 37 rows at distance 3 in the same way. For one output a class is
fixed by `n` and `d`, so a row is new exactly when the catalogue has no
single-output class of its `n` at distance 3. 13 are new, at `n` = 65, 119,
231, 575, 727, 5019, 11455, 24327, 32895, 48655, 65535, 65791 and 131071; the
last eight are in the large file. The other 24 rows land on held classes: 21
first came from the earlier imports of the upstream tables, and 3 from the
exhaustive `n <= 38` classification.

## Licence

At commit `cae4982` the upstream repository stated no licence. The files in
`upstream/` are included unchanged, with attribution, so that the catalogue's
provenance resolves inside this repository and the circuits can be rebuilt.
They remain the work of their authors and are not covered by any licence later
chosen for this repository's own code. By commit `4627014` the upstream
repository is licensed under the Apache License 2.0, and the files in
`upstream_unified/` and `upstream_large_unified/` keep those terms; the
licence text is [`upstream_unified/LICENSE`](upstream_unified/LICENSE). See
[`../../THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md).

## Reproduce

From the repository root, with the environment in [`../../requirements.txt`](../../requirements.txt):

```bash
.venv/bin/python sources/borrowed_identities/export_circuits.py --check      # rebuild from upstream, compare (~35 s)
.venv/bin/python sources/borrowed_identities/export_unified.py --check       # the unified tables (~9 min)
.venv/bin/python sources/borrowed_identities/export_large_unified.py --check # the larger unified table (~9 min)
.venv/bin/python -m unittest discover -s sources/borrowed_identities/tests   # the checks above (~1 min)
.venv/bin/python master_catalog/migrations/distance_two_2026_10_07.py --dry-run   # the merge, written nowhere (seconds)
```
