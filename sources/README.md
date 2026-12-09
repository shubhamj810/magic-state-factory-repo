# Where the protocols come from

Each folder holds the protocols of one source, with the code that rebuilt or
checked them and its tests. Rows of the
[master catalogue](../master_catalog/) name these files in their `sources`.

| folder | what it holds |
|---|---|
| [`classification/`](classification/) | the Pareto frontier of the exhaustive classification of every protocol with `n <= 54` (Wills, Jain and Singh), copied unchanged, and in `legacy/` the repository's own earlier classification stages, which that classification supersedes |
| [`borrowed_identities/`](borrowed_identities/) | the distance-2 catalogues and code of Singh, Gidney and Jones, copied byte for byte, with an explicit, re-verified circuit for every row |
| [`transversal_t_codes/`](transversal_t_codes/) | the one-qubit transversal-`T` codes of Jain and Albert and of A. Gong, rebuilt from their doubling constructions and written as factories |
| [`symmetry_sat_search/`](symmetry_sat_search/) | the symmetry-slot and ansatz-free SAT searches and the verified circuits they found |

Until 8 December 2026 these four folders sat at the top level of the
repository. Files written before then may name them by their old paths, as the
repository map in the [top-level README](../README.md#repository-map) explains.
