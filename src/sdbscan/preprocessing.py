"""Input preparation for sDBSCAN.

The paper (Xu & Pham, NeurIPS 2024, Sec. 3.1, Alg. 2-4) assumes every point
lies on the unit sphere S^(d-1). It does not show a normalisation step, so we
add one explicitly (deviation D-01 in docs/ALGORITHM_DEVIATIONS.md).
"""

import numpy as np


def normalize_rows(X):
    """Scale every row of X to unit L2 norm.

    Parameters
    ----------
    X : array-like, shape (n, d)
        Data points, one per row.

    Returns
    -------
    numpy.ndarray, shape (n, d), dtype float64
        A new array whose rows have norm 1 and point in the same direction
        as the rows of X. X itself is not changed.

    Raises
    ------
    ValueError
        If X is not 2-D, is empty, contains NaN or inf, or has a zero row
        (a zero vector has no direction, so cosine distance is undefined).
    """
    X = np.asarray(X, dtype=np.float64)

    if X.ndim != 2:
        raise ValueError(f"X must be 2-D (n, d), got shape {X.shape}")
    if X.shape[0] == 0 or X.shape[1] == 0:
        raise ValueError(f"X must be non-empty, got shape {X.shape}")
    if not np.all(np.isfinite(X)):
        raise ValueError("X contains NaN or inf")

    norms = np.linalg.norm(X, axis=1)
    zero_rows = np.flatnonzero(norms == 0.0)
    if zero_rows.size > 0:
        raise ValueError(f"X has zero rows at indices {zero_rows[:10].tolist()}")

    # Division creates a new array, so the caller's X is never modified.
    return X / norms[:, np.newaxis]
