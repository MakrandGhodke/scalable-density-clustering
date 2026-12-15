# Algorithm deviations

Every place where our Python code differs from, or adds to, the paper (Xu & Pham, NeurIPS 2024).

| ID | Paper says | We do | Why | Impact |
| --- | --- | --- | --- | --- |
| D-01 | Input X is assumed to lie on the unit sphere S^(d-1); no normalisation step is shown | Explicit `normalize_rows` before Algorithm 2 | Makes the paper's input requirement visible and testable | None on results; cosine distance is scale-invariant. Reference C++ does the same: `transformData` divides each column by its norm for Cosine (`src/Utilities.h`) |
| D-02 | Random projections use Structured Spinners HD3HD2HD1 with the Fast Hadamard Transform (Sec. 3.3) | Dense Gaussian matrix R with N(0,1) entries | Lemma 1 is proven for Gaussian vectors; simpler to verify first | Slower: O(dD) per point instead of O(D log D). Hadamard version is optional M4 work. Reference C++: 3 rotations (`n_rotate = 3`) of sign flips and a fast Walsh-Hadamard transform, vector padded to a power of two, first `n_proj` outputs kept, float32 |
| D-03 | Alg. 2 says "closest / furthest" random vectors without defining the sign | Closest = largest signed q·r, furthest = smallest | Follows Sec. 3.1: "argmax \|q·r\| = argmax q·r w.l.o.g." | Confirmed in the authors' C++ (`src/sDbscan.cpp`, preprocessing): closest keeps the largest signed projection, furthest keeps the largest of `-value`, i.e. the smallest signed. Both are stored best first |
| D-04 | Paper does not specify tie handling | Equal projections: lower index first (stable sort), float64 | Determinism for tests. Reference C++ uses a priority queue that replaces only on a strictly greater value, so at the top-k boundary the earlier index is kept (same as ours); order among equal values inside the kept set is unspecified there | Only matters for exact ties (duplicate points) |

Reference checked: https://github.com/NinhPham/sDbscan, commit 434fc09 (2024-11-01), read only, not built.
