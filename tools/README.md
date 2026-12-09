# Shared code

| folder | what it holds |
|---|---|
| [`factorylib/`](factorylib/) | the code the workflows share: the parent model, an exact fault-distance verifier that shares no code with the catalogue's own, and gate metrics such as the `T`-count. The classification stages, the symmetry-SAT search and `master_catalog/verify_catalog.py` import it |
| [`parent_first/`](parent_first/) | given a fixed geometry of check qubits, which output gates it can carry at a requested distance |
