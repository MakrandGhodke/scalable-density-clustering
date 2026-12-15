"""Cosine distance, the native measure of sDBSCAN (Xu & Pham, NeurIPS 2024, Sec. 3.1).

For unit vectors x and q:

    dist(x, q) = 1 - x . q

It is 0 for identical directions, 1 for orthogonal ones and 2 for opposite
ones. It relates to the Euclidean distance on the sphere by
||x - q||^2 = 2 * dist(x, q). Algorithm 3 uses it in the test dist(x, q) <= eps.
"""

import numpy as np


def cosine_distance(X, Q):
    """Pairwise cosine distance between unit rows of X and unit rows of Q.

    Parameters
    ----------
    X : array-like, shape (n, d)
        Unit-norm rows (use ``normalize_rows`` first).
    Q : array-like, shape (p, d)
        Unit-norm rows. A single point can be passed as shape (d,).

    Returns
    -------
    numpy.ndarray, shape (n, p)
        D[i, j] = 1 - X[i] . Q[j], clipped to [0, 2].

    Notes
    -----
    The rows are assumed to be unit vectors and are not re-normalised here,
    because sDBSCAN normalises once before Algorithm 2. Rounding can make
    1 - x . q fall slightly outside [0, 2] (for example -2e-16 for x == q);
    clipping removes that.
    """
    X = np.atleast_2d(np.asarray(X, dtype=np.float64))
    Q = np.atleast_2d(np.asarray(Q, dtype=np.float64))
    if X.shape[1] != Q.shape[1]:
        raise ValueError(f"dimension mismatch: X has d={X.shape[1]}, Q has d={Q.shape[1]}")

    return np.clip(1.0 - X @ Q.T, 0.0, 2.0)
