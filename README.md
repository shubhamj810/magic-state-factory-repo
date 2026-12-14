# Magic-state factory protocols: a verified catalogue

This repository is a **catalogue of magic-state distillation factory
protocols**. Each is stored as an explicit circuit, and every number published
about a circuit is re-derived from that circuit, never taken on trust. A distance
a source certifies but that could not be re-measured is printed separately and
marked as such. The protocols come from:

- an **exhaustive classification** of every protocol with up to 54 inputs;
- the **borrowed-identity searches** of Singh, Gidney and Jones, for
  distance 2;
- the **transversal-T codes** of Jain and Albert, built by doubling, up to
  distance 31, and shorter ones from the codes of A. Gong;
- **AI-assisted and symmetry-constrained searches** for larger and better ones;
- the **published literature**;
- **community contributions** from outside authors, verified to the same bar.

**Browse and search it at
<https://shubhamj810.github.io/magic-state-factory-repo/>.** You can filter by
parameters, output gate, T-count, overhead exponent, origin or cited paper,
and open any factory's circuit. The site is rebuilt from
`master_catalog.json` on every push (see [`website/`](website/)).

**Contribute a factory.** This catalogue is a community effort. Send factories
in any format, such as a paper, matrices, code or a notebook, as a pull request
to [`community_contributions/submissions/`](community_contributions/submissions/)
or attached to an issue. We verify each one to the same standard as the rest of
the catalogue and credit you on every class it adds. See
[`community_contributions/`](community_contributions/) for details.

## The database: `master_catalog/`

**[`master_catalog/master_catalog.json`](master_catalog/master_catalog.json) is
the database.** Every row is one factory class and carries its own circuit. It
also records how the class was found, where it came from, and which papers to
cite. [`master_catalog/MASTER_CATALOG.md`](master_catalog/MASTER_CATALOG.md) is
a generated, human-readable view of the same rows.
[`master_catalog/README.md`](master_catalog/README.md) documents the schema, the
verification bar and the merge process.

A factory consumes `n` noisy `T` states and outputs `k` magic qubits. Its
circuit is a list of parity-rotation `columns` over `N` wires: wires `0..k-1`
are the outputs and the rest are postselected checks. `d` is the circuit's
fault distance. Each row also gives the circuit's **Clifford correction**: the
`S` and `CZ` gates that make its action exactly the gate shown (see below).

The catalogue holds **3019 classes**:

- `n = 8..262142`, `k = 1..974` and `d = 2..40`. The sweep here proves
  `d = 2..7`. On 200 rows `d`, from 4 to 40, is a bound certified by a theorem
  or an exhaustive search whose evidence is in this repository, and on 33 of
  them (`d >= 13`) it is a lower bound only;
- 1323 classes at distance 2, most of them from the borrowed-identity searches
  (including their two October 2026 unified searches) and this repository's
  symmetry-SAT search;
- 869 classes stored in
  [`master_catalog_large.json`](master_catalog/master_catalog_large.json),
  because their columns would take the main file past GitHub's recommended
  50 MB: 787 as the rule that builds them (604 two-group circuits of 1026 to
  262142 rotations, 138 San-José GRS codes, 32 four-block circuits, 12
  punctured Reed–Muller codes and one `CCZ`-frame circuit), and 82 as their
  columns, compressed;
- 229 classes with `n <= 54` and `d >= 3`, including all 74 Pareto points of
  the length-54 classification.

```bash
.venv/bin/python master_catalog/verify_catalog.py            # re-derive every row from its columns
.venv/bin/python master_catalog/merge_results.py new.json    # verify and merge new results (seconds)
.venv/bin/python master_catalog/verify_catalog.py --changed  # re-verify just the rows a merge changed
```

### One row per magic state: the `GL(k,2)` key

The catalogue deduplicates on **`(n, k, d, gate up to GL(k,2))`**, the CNOT+S
output equivalence. Two circuits at the same distance are one row when their
output gates differ only by an invertible change of the output basis (a CNOT
frame) and diagonal Clifford corrections. Such circuits prepare the same magic
state: `T0·T1` and `T0·CS01` are one class. Circuits at different distances are
always different rows.
[`master_catalog/glcanon.py`](master_catalog/glcanon.py) decides the relation;
[`docs/theory/02_classification.md`](docs/theory/02_classification.md) explains it.

### Clifford corrections

A row's `gate` names only the non-Clifford part of what its rotations deposit.
With every rotation a `T`, the rest is a diagonal Clifford: `S` powers and
`CZ`s on the wires, which the factory applies after the rotations and before it
measures the checks. Every row stores this correction (`clifford_correction`),
derived from its columns by the weight expansion of Bravyi and Haah (2012). It
also stores whether the correction can be avoided by running some rotations as
`T³`, `T⁵` or `T†` instead of `T` (`rotation_powers`). For a code this is a
transversal `T` gate in the sense of Jain and Albert.

- 42 classes need no correction at all;
- 1935 need none once some rotations run at another power of `T`;
- 1042 need `S` or `CZ` gates whatever the powers, which the verifier proves.

[`master_catalog/clifford.py`](master_catalog/clifford.py) computes all three.
The verifier then checks the logical action two more ways. It evaluates the
corrected circuit's phase input by input, and on small circuits it simulates
the circuit gate by gate. The website can filter on whether a factory needs a
correction.

### Error coefficients

Where the distance is exact, every row also stores `A_d`: how many faults of
weight `d` pass every check and damage the output. An accepted run then has a
damaged output with probability `A_d p^d` to leading order, with `p` the error
rate of one input `T` state. The 15-to-1 has `A_3 = 35`, the 8-`T` `CCZ`
factory `A_2 = 28`.
[`master_catalog/errorcoeff.py`](master_catalog/errorcoeff.py) counts it
exactly, as the accepted faults less the harmless ones, each counted by the
MacWilliams identity or by enumeration. Of the 2986 exact rows, 2854 have a
count. 133 of those counts also cite evidence files (`A_d_evidence`) from
other programs. The verifier checks that each file's record is bound to the
row's columns, and wherever `errorcoeff.py` reaches, its count must agree.
Since 9 November 2026, 37 rows with `127 <= n < 500` carry counts by two programs
from the round-6 housekeeping search
([`certificates/round6/`](certificates/round6/README.md)). The other 132 rows have
`A_d = null`: circuits of 410 to 4284 rotations at `d >= 6`, and 19 four-block
circuits at `d = 3` with `n >= 1199`, out of reach of both methods. On
`410.2.11.a` and `441.1.13.a` a counting theorem for doubled factories gives a
value and on `462.4.9.a` one program does, which is not enough to store
([`certificates/round6/`](certificates/round6/README.md)). The count belongs to the stored
circuit: another circuit of the same class can have a different `A_d`.

## Where the protocols come from

Each row's **regime** says briefly how the class was found. Its **citation**
names the papers that credit it, linked where they are published.

| source | what it contributes | regime(s) |
|---|---|---|
| **Exhaustive classification**, `n <= 54` (Wills, Jain and Singh; [paper](https://arxiv.org/abs/2609.30860), [code and theory](https://github.com/AWillsQuantum/generalised_triorthogonal_classification), [data](https://figshare.com/articles/dataset/Generalised_Triorthogonal_Code_Classification_Through_Length_54_Data/33717319)) | every generalised triorthogonal protocol with `n <= 54` and exact `d_Z >= 3`, up to CNOT+S. Its 74 Pareto points (undominated in inputs `n` and wires `N`) are copied in [`sources/classification/length54/`](sources/classification/length54/); a test checks that every other class the catalogue holds in that window is dominated by one | `exhaustive classification n<=54 (Pareto point)`, `exhaustive classification n<=54` |
| **Borrowed-identity searches** (Singh, Gidney and Jones; [paper](https://arxiv.org/abs/2606.28518), [code and data](https://github.com/shraggy/Magic_state_factory_search)) | the paper's catalogue of distance-2 factories: two-group and symmetry-free searches over borrowed-identity circuits. Copied, with an explicit circuit rebuilt for every row, in [`sources/borrowed_identities/`](sources/borrowed_identities/): the first catalogue's 185 level-3 circuits give 179 classes here, and the October 2026 unified search 377 more, 127 of them stored as their construction in the large file. Its larger run of 27 and 28 October gives 697 more, 684 at distance 2 and 13 single-output classes at distance 3, 478 of them in the large file. Not counted as an AI discovery | `borrowed-identity search: two-group`, `borrowed-identity search: symmetry-free`, `borrowed-identity search: SAT recovery` |
| **AI-assisted search** (Jain, Wills and Singh; [paper](https://arxiv.org/abs/2610.06535)) | AI search campaigns run in the companion repository `magic-states-AI`, from punctured simplex and Reed–Muller parents and Wills's parent codes, including the pure-T distillation-exponent (`γ`) frontier, and the public search for generalised triorthogonal protocols at lengths 55–64 | `AI search`, `AI search: …`, `AI search (gamma frontier): …` |
| **Symmetry-constrained SAT search** (same paper) | CP-SAT searches over symmetric column orbits and ansatz-free SAT, in [`sources/symmetry_sat_search/`](sources/symmetry_sat_search/). Not counted as an AI discovery | `symmetry-SAT search` |
| **Transversal-T codes** (Jain and Albert; [paper](https://doi.org/10.1109/JSAIT.2025.3570832), [arXiv](https://arxiv.org/abs/2408.12752)) | one-qubit codes with a transversal `T`, built by doubling self-dual and quadratic-residue CSS codes: all fifteen codes of each of the paper's two tables, `[[15,1,3]]` to `[[3239,1,31]]`, rebuilt from the paper's construction in [`sources/transversal_t_codes/`](sources/transversal_t_codes/). 25 new classes, with the paper's distances as certificates. Not counted as an AI discovery | `Jain-Albert doubling: weak triply even family`, `Jain-Albert doubling: triorthogonal family` |
| **Triply even transversal-T codes** (A. Gong; [note and code](https://github.com/gongaa/RM127/tree/main/triply-even)) | her doubly even self-dual `[[41,1,9]]` and `[[65,1,13]]` codes, doubled with quantum QR codes onto `[[95,1,7]]`: `[[177,1,9]]`, `[[271,1,11]]`, `[[401,1,13]]` and `[[559,1,15]]`, each shorter than the Jain–Albert code of the same distance and needing no `S` or `CZ` correction. Rebuilt in [`sources/transversal_t_codes/`](sources/transversal_t_codes/) from her two self-dual codes. 4 new classes. Her `[[559,1,15]]` doubled on with the paper's self-dual codes gives `[[761,1,17]]` to `[[3195,1,31]]`, each 16 qubits shorter than Table I: 8 more classes, built here and credited to both works. Not counted as an AI discovery | `Gong doubling: triply even family`, `Jain-Albert doubling of Gong's codes` |
| **Literature** | published protocols: Bravyi & Kitaev, Bombín & Martin-Delgado, Bravyi & Haah, Campbell & Howard, Litinski, Nezami & Haah, Haah & Hastings, Jacinto et al., Gong et al., and others. Some are rebuilt from the paper's construction, such as the 72-`T` → `CCZ` protocol at distance 6 of Gong et al., stored as one circuit on 18 wires. | cited in the row's `citations`, linked to the DOI or arXiv page |
| **Community contributions** | protocols from outside authors, verified here; a class new to the catalogue is cited to its contributor | `community contribution` |

A published class is credited to its paper. The rest
of the credit rules are in [`master_catalog/README.md`](master_catalog/README.md).

### Distance-2 factories: `sources/borrowed_identities/`

The catalogue holds distance 2 and up. Most distance-2 classes come from
S. Singh, C. Gidney and C. Jones, *Borrowed Identities: Malleable Distillation
Factories and a Unified Numerical Search*,
[arXiv:2606.28518](https://arxiv.org/abs/2606.28518). Their search finds
distance-2 factories at every level of the Clifford hierarchy, and their code
and catalogue are in
[`shraggy/Magic_state_factory_search`](https://github.com/shraggy/Magic_state_factory_search).
[`sources/borrowed_identities/`](sources/borrowed_identities/) holds a byte-identical copy of
that catalogue and code. It also holds an explicit, re-verified circuit for every
row at levels 2, 3 and 4. Each imported class is credited to the paper, unless
an earlier work published it, in which case that work alone is credited.

Only level 3 (`T` inputs) is merged into the master catalogue. The level-2 and
level-4 circuits stay in that folder. The length-54 classification covers
`d ≥ 3` only, so its claims say nothing about distance 2.

### Transversal-T codes: `sources/transversal_t_codes/`

S. P. Jain and V. V. Albert, *Transversal Clifford and T-gate codes of short
length and high distance*, IEEE JSAIT 6, 127 (2025),
[arXiv:2408.12752](https://arxiv.org/abs/2408.12752), build one-qubit codes
with a transversal `T` gate up to distance 31. The paper prints their
parameters, not their matrices.
[`sources/transversal_t_codes/build_codes.py`](sources/transversal_t_codes/build_codes.py)
builds every code of both of its tables from the classical codes it names,
and writes each one as a factory. That is 27 codes, 25 of them new to the
catalogue.

The catalogue's fault sweep proves only a floor at these lengths. Each row
carries the paper's distance as a certified lower bound (`d_certified`) and an
explicit fault of exactly that weight (`d_upper`). Where the repository checks
every input distance of the doubling theorem, through `[[1011,1,19]]`, that
certified distance is the row's `d` and the row is exact. The codes from
`[[1301,1,21]]` on rest on the minimum distances of the extended QR codes of
length 168, 192 and 200 as the paper's Table II states them. The repository
proves the first (24, for `[168,84]`, by a Brouwer–Zimmermann bound in C) and
counts the other two as sure (the owner's decision of 2026-11-07), so these
rows are exact at the paper's distance too, and their evidence says which
inputs come from the paper. Ten of the triorthogonal codes need a `[[69,1,13]]` code. The
paper takes it from a `[70,35,14]` code that is only formally self-dual.
[`sources/transversal_t_codes/search_sd70.py`](sources/transversal_t_codes/search_sd70.py)
found a self-dual `[70,35,12]` code whose words through one coordinate all
weigh at least 14, which is enough.

### Distances certified by tropidist

The exact distance solver tropidist of B. Cheng, N. Guo and F. Pan
([arXiv:2611.08247](https://arxiv.org/abs/2611.08247)) was run on every row
whose distance the catalogue does not prove exactly. First it reproduced the
exact distance of 1,752 rows that are already pinned. On the 62 open rows it
made eleven exact at `d = 6` with the catalogue's own proof, and certified the
distance of eighteen more. See
[`certificates/tropidist/`](certificates/tropidist/README.md).

### Second proofs by QEDist-RS

QEDist-RS, the Rust solver of J. Y. Lee's QEDist
([arXiv:2611.21709](https://arxiv.org/abs/2611.21709)) written by T. H. Yang,
was run on the 142 rows whose exact distance rested on a single certificate.
It excluded every lighter fault on 46 of them, among them all six that rested
on tropidist alone, so each now has two independent proofs. On 85 circuits
derived from catalogue rows, with distances the catalogue's own sweep pinned,
it returned the same distance every time. It also found a fault on each of the
33 rows whose distance is open, which bounds the distance from above. See
[`certificates/qedist/`](certificates/qedist/README.md).

A. Gong found two doubly even self-dual codes, `[[41,1,9]]` and `[[65,1,13]]`,
and doubled them onto `[[95,1,7]]` in a note in her repository
[`gongaa/RM127`](https://github.com/gongaa/RM127/tree/main/triply-even). The
result is four triply even codes, `[[177,1,9]]`, `[[271,1,11]]`,
`[[401,1,13]]` and `[[559,1,15]]`, shorter than the paper's 185, 279, 417 and
575 qubits. `T` on every qubit is their logical `T` or `T†`, with no `S` or
`CZ`. The same script builds them from her two self-dual codes, and its tests
prove both of those codes' distances by enumerating all 2^20 and 2^32 words of
their stabiliser spaces. Doubling her `[[559,1,15]]` further with the
self-dual codes the paper uses from distance 17 on gives eight more codes,
`[[761,1,17]]` to `[[3195,1,31]]`, each 16 qubits shorter than the paper's
Table I code of the same distance. They are built here with the paper's method
from her codes, and credited to both. See
[`sources/transversal_t_codes/README.md`](sources/transversal_t_codes/README.md).

## Context for AI agents: `agent_context/`

[`agent_context/`](agent_context/) is a self-contained briefing pack for an agent
(or a person) continuing the search. It covers:

- the data model and metrics;
- the rules learned from real mistakes;
- what is closed by theorem and what is still open;
- the verification contract;
- search techniques and their measured costs;
- the history of every campaign, and the baselines a new result must beat.

It was written alongside the AI campaigns in `magic-states-AI` and imported
here. The catalogue says *which* factories exist; the pack says what is known,
what has been tried, and what will fool you. Start with
[`agent_context/README.md`](agent_context/README.md). Its stdlib verifier runs
anywhere:

```bash
python3 agent_context/reference/verify_factory.py --selftest
```

## Contributing protocols: `community_contributions/`

Protocols can be submitted **in any format**: a paper or arXiv link, matrices,
circuits, code, a notebook, or a precise description. Send them as a folder in
[`community_contributions/submissions/`](community_contributions/submissions/)
by pull request, or attach or link them in an issue. Say who to credit and
whether the protocols may be redistributed with the catalogue.

The maintainers then:

1. convert the protocols into the catalogue's input format;
2. verify every protocol to the same bar as a catalogue row, with
   `community_contributions/check_submission.py`;
3. merge them into the master catalogue;
4. cite the contributor on every class new to the catalogue. A class already
   held keeps its credit.

[`community_contributions/README.md`](community_contributions/README.md)
describes what to send and how the maintainers process it.

## Repository map

| path | purpose |
|---|---|
| [`master_catalog/`](master_catalog/) | **the database**, its verifier, merge tool and one-off migrations |
| [`website/`](website/) | the searchable website, built from `master_catalog.json` and deployed to GitHub Pages |
| [`sources/`](sources/) | where the protocols come from, one folder per source |
| [`sources/classification/`](sources/classification/) | the length-54 classification's Pareto frontier (byte-identical copy, CC BY 4.0), and the repository's earlier classification stages |
| [`sources/borrowed_identities/`](sources/borrowed_identities/) | the Borrowed Identities catalogue and code (Singh, Gidney and Jones), byte-identical, with an explicit circuit for every row |
| [`sources/transversal_t_codes/`](sources/transversal_t_codes/) | the transversal-T codes of Jain and Albert and of A. Gong, rebuilt from their doubling constructions, as factories |
| [`sources/symmetry_sat_search/`](sources/symmetry_sat_search/) | symmetry-slot and ansatz-free SAT search engines and their verified examples |
| [`certificates/`](certificates/) | evidence behind distances and `A_d` counts beyond the catalogue's own sweep: [`theorems/`](certificates/theorems/), [`tropidist/`](certificates/tropidist/), [`qedist/`](certificates/qedist/), [`zaratan/`](certificates/zaratan/) and the research rounds [`round1/`](certificates/round1/), [`round2/`](certificates/round2/), [`round6/`](certificates/round6/) |
| [`tools/`](tools/) | shared code: [`factorylib/`](tools/factorylib/) (parent model, verification, gate metrics) and [`parent_first/`](tools/parent_first/) (analyse one check parent and the gates it carries) |
| [`docs/theory/`](docs/theory/) | mathematical notes, result provenance and figures |
| [`community_contributions/`](community_contributions/) | how outside authors submit protocols, and the tool that checks them |
| [`agent_context/`](agent_context/) | the context pack for agents continuing the search |
| [`tests/`](tests/) | what the repository would accept as a result: a mutation sweep over every acceptance boundary, and the exit-code contract |

The folders under `sources/`, `certificates/`, `tools/` and `docs/` sat at the
top level until 8 December 2026. The code, the documentation and the catalogue
use the paths above. Records written before that date keep the old paths as
written: the copied evidence, run logs and the generated catalogues of the
legacy classification stages, several of which are pinned by SHA-256. An old
path maps onto a new one by its first folder:

| old | now |
|---|---|
| `classification/`, `borrowed_identities/`, `transversal_t_codes/`, `symmetry_sat_search/` | `sources/` + the same name |
| `theorem_certificates/`, `tropidist_certificates/`, `zaratan_certificates/` | `certificates/theorems/`, `certificates/tropidist/`, `certificates/zaratan/` |
| `round1_certificates/`, `round2_certificates/`, `round6_certificates/` | `certificates/round1/`, `certificates/round2/`, `certificates/round6/` |
| `factorylib/`, `parent_first/` | `tools/` + the same name |
| `theory/` | `docs/theory/` |

## Setup

Use a fresh Python 3.12 environment; it is the only version the suite has been
run on. The pinned direct dependencies avoid the NumPy/binary-extension ABI
conflicts that installing OR-Tools into an existing Conda base environment
commonly causes.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

## Verify the repository

```bash
.venv/bin/python verify_repo.py
```

This runs every test suite and prints how many tests each discovered and ran. A
missing solver dependency, a skipped test, or a suite that collected nothing is
reported as a failure rather than hidden. The full row-by-row re-verification of
the database is separate:

```bash
.venv/bin/python master_catalog/verify_catalog.py
```

It takes about twenty minutes on one core; `--changed` re-verifies only the
rows that differ from the committed catalogue, in seconds.
[`REPRODUCING.md`](REPRODUCING.md) has every rebuild and search command, with
expected outputs and runtimes.

## Data and provenance

- **The length-54 frontier** is copied unmodified from the classification's own
  delivery. Its commit and SHA-256 are in
  [`sources/classification/length54/README.md`](sources/classification/length54/README.md).
- **The Borrowed Identities catalogue and code** are copied unmodified from
  the upstream repository. The commit and SHA-256s are in
  [`sources/borrowed_identities/README.md`](sources/borrowed_identities/README.md) and pinned
  by its tests.
- **The transversal-T codes** of Jain and Albert are built here from the
  paper's construction, with no files copied. Gong's codes, and the eight
  doubled on from them, are built from her two self-dual codes, whose stabilisers are copied from her repository
  under its MIT licence. See
  [`sources/transversal_t_codes/README.md`](sources/transversal_t_codes/README.md).
- **Third-party data** the repository uses is listed, with its terms, in
  [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- **Per-row provenance** is in each row's `sources`: the file, record and
  construction every circuit came from. Where each claim is certified is mapped
  in [`docs/theory/PROVENANCE.md`](docs/theory/PROVENANCE.md).

## Licence

The repository's own code and data, the master catalogue included, are licensed
under the [Apache License 2.0](LICENSE), the licence of the Borrowed Identities
repository. Files copied from other projects keep their own terms, which
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) lists.
