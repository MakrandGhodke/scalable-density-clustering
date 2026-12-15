"""Algorithm 2 (Preprocessing) of sDBSCAN, Xu & Pham, NeurIPS 2024.

Paper, Alg. 2:
    Inputs: X in S^(d-1), D random vectors r_i, k, m = O(minPts)
    1. for each q in X: store the top-k closest and top-k furthest vectors r_i
    2. for each r_i:    store the top-m closest and top-m furthest points

Intuition: Algorithm 3 later compares a point q only with the points listed
for q's own random vectors, instead of with all n points.

Definitions we use (deviations D-02 and D-03 in docs/ALGORITHM_DEVIATIONS.md):
- r_i has i.i.d. N(0, 1) entries (dense Gaussian; the paper's fast Hadamard
  variant comes later).
- "closest" = largest signed projection x . r_i, "furthest" = smallest.
- Ties are broken by the lower index, so results are deterministic.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Preprocessed:
    """Output of Algorithm 2. All index arrays are int64.

    R            (D, d)  the random vectors, one per row
    point_close  (n, k)  for each point, its k closest vectors (best first)
    point_far    (n, k)  for each point, its k furthest vectors (best first)
    vector_close (D, m)  for each vector, its m closest points (best first)
    vector_far   (D, m)  for each vector, its m furthest points (best first)
    """

    R: np.ndarray
    point_close: np.ndarray
    point_far: np.ndarray
    vector_close: np.ndarray
    vector_far: np.ndarray
    seed: int
    D: int
    k: int
    m: int


def random_vectors(D, d, rng):
    """Draw D random vectors in R^d with i.i.d. N(0, 1) entries, shape (D, d)."""
    return rng.standard_normal((D, d))


def _top_indices(A, count, largest, chunk=2048):
    """For each row of A, indices of its `count` largest (or smallest) values.

    Ordered best first; equal values are ordered by lower column index
    (stable sort). Works in row chunks to bound memory.
    """
    out = np.empty((A.shape[0], count), dtype=np.int64)
    for start in range(0, A.shape[0], chunk):
        block = A[start : start + chunk]
        key = -block if largest else block
        out[start : start + chunk] = np.argsort(key, axis=1, kind="stable")[:, :count]
    return out


def preprocess(X, D, k, m, seed):
    """Algorithm 2: index points by random vectors and vectors by points.

    Parameters
    ----------
    X : array, shape (n, d)
        Points with unit L2 norm (use ``normalize_rows`` first).
    D : int
        Number of random vectors.
    k : int
        Closest and furthest vectors kept per point (1 <= k <= D).
    m : int
        Closest and furthest points kept per vector (1 <= m <= n).
    seed : int
        Seed for the random vectors. A new Generator is created per call.

    Returns
    -------
    Preprocessed

    Notes
    -----
    If 2k > D (or 2m > n) the closest and furthest sets can overlap.
    Memory: the projection matrix P of shape (n, D) is held in full.
    """
    X = np.asarray(X, dtype=np.float64)
    if X.ndim != 2 or X.shape[0] == 0:
        raise ValueError(f"X must be 2-D and non-empty, got shape {X.shape}")
    n, d = X.shape
    if not np.all(np.isfinite(X)):
        raise ValueError("X contains NaN or inf")
    if not np.allclose(np.linalg.norm(X, axis=1), 1.0, atol=1e-9, rtol=0.0):
        raise ValueError("rows of X must have unit norm; call normalize_rows first")
    if not (1 <= D):
        raise ValueError(f"D must be >= 1, got {D}")
    if not (1 <= k <= D):
        raise ValueError(f"k must satisfy 1 <= k <= D={D}, got {k}")
    if not (1 <= m <= n):
        raise ValueError(f"m must satisfy 1 <= m <= n={n}, got {m}")

    rng = np.random.default_rng(seed)
    R = random_vectors(D, d, rng)
    P = X @ R.T  # P[j, i] = x_j . r_i, shape (n, D)

    # Alg. 2 line 2: per point (row of P), pick vectors (columns).
    point_close = _top_indices(P, k, largest=True)
    point_far = _top_indices(P, k, largest=False)
    # Alg. 2 line 3: per vector (column of P), pick points (rows).
    PT = np.ascontiguousarray(P.T)  # (D, n)
    vector_close = _top_indices(PT, m, largest=True)
    vector_far = _top_indices(PT, m, largest=False)

    return Preprocessed(R, point_close, point_far, vector_close, vector_far, seed, D, k, m)
