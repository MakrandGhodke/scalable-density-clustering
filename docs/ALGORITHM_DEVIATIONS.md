# Algorithm deviations

Every place where our Python code differs from, or adds to, the paper (Xu & Pham, NeurIPS 2024).

| ID | Paper says | We do | Why | Impact |
| --- | --- | --- | --- | --- |
| D-01 | Input X is assumed to lie on the unit sphere S^(d-1); no normalisation step is shown | Explicit `normalize_rows` before Algorithm 2 | Makes the paper's input requirement visible and testable | None on results; cosine distance is scale-invariant |
| D-02 | Random projections use Structured Spinners HD3HD2HD1 with the Fast Hadamard Transform (Sec. 3.3) | Dense Gaussian matrix R with N(0,1) entries | Lemma 1 is proven for Gaussian vectors; simpler to verify first | Slower: O(dD) per point instead of O(D log D). Hadamard version is optional M4 work |
| D-03 | Alg. 2 says "closest / furthest" random vectors without defining the sign | Closest = largest signed q·r, furthest = smallest | Follows Sec. 3.1: "argmax \|q·r\| = argmax q·r w.l.o.g." | To be confirmed against the authors' C++ source |
