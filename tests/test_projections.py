"""Tests 3-9 of the plan: Algorithm 2 (preprocess) against a brute-force reference."""

import numpy as np
import pytest

from sdbscan.preprocessing import normalize_rows
from sdbscan.projections import preprocess, random_vectors

N, DIM, D, K, M, SEED = 200, 10, 64, 3, 7, 123


@pytest.fixture(scope="module")
def X():
    return normalize_rows(np.random.default_rng(5).normal(size=(N, DIM)))


@pytest.fixture(scope="module")
def result(X):
    return preprocess(X, D=D, k=K, m=M, seed=SEED)


def brute_force(X, R, k, m):
    """Independent reference written as plain loops over full sorts.

    Sorts (value, index) pairs in Python so that the tie rule is spelled out:
    best value first, lower index first on equal values.
    """
    P = X @ R.T
    n, D_ = P.shape

    def top(values, count, largest):
        order = sorted(range(len(values)), key=lambda i: (-values[i] if largest else values[i], i))
        return order[:count]

    pc = np.array([top(P[j, :], k, True) for j in range(n)])
    pf = np.array([top(P[j, :], k, False) for j in range(n)])
    vc = np.array([top(P[:, i], m, True) for i in range(D_)])
    vf = np.array([top(P[:, i], m, False) for i in range(D_)])
    return pc, pf, vc, vf


def test_matches_brute_force(X, result):
    # Test 3. The reference gets the random vectors from the result itself,
    # so this checks the selection logic (Alg. 2 lines 2 and 3) exactly.
    pc, pf, vc, vf = brute_force(X, result.R, K, M)
    np.testing.assert_array_equal(result.point_close, pc)
    np.testing.assert_array_equal(result.point_far, pf)
    np.testing.assert_array_equal(result.vector_close, vc)
    np.testing.assert_array_equal(result.vector_far, vf)


def test_shapes_dtypes_ranges(result):
    # Test 4.
    assert result.R.shape == (D, DIM)
    assert result.point_close.shape == result.point_far.shape == (N, K)
    assert result.vector_close.shape == result.vector_far.shape == (D, M)
    for arr, upper in [
        (result.point_close, D),
        (result.point_far, D),
        (result.vector_close, N),
        (result.vector_far, N),
    ]:
        assert arr.dtype == np.int64
        assert arr.min() >= 0 and arr.max() < upper
        assert all(len(set(row)) == len(row) for row in arr)  # no repeats in a row


def test_ordering(X, result):
    # Test 5. Projection values must be monotone along each output row.
    P = X @ result.R.T
    rows = np.arange(N)[:, None]
    cols = np.arange(D)[:, None]
    assert np.all(np.diff(P[rows, result.point_close], axis=1) <= 0)
    assert np.all(np.diff(P[rows, result.point_far], axis=1) >= 0)
    assert np.all(np.diff(P[result.vector_close, cols], axis=1) <= 0)
    assert np.all(np.diff(P[result.vector_far, cols], axis=1) >= 0)


def test_closest_and_furthest_disjoint(result):
    # Test 6. Valid because 2k <= D and 2m <= n here.
    for close, far in [
        (result.point_close, result.point_far),
        (result.vector_close, result.vector_far),
    ]:
        assert all(set(c).isdisjoint(f) for c, f in zip(close, far))


def test_closest_is_argmax(X, result):
    # Meaning check: top-1 closest vector of q is arg max_i q . r_i (paper's r*).
    P = X @ result.R.T
    np.testing.assert_array_equal(result.point_close[:, 0], P.argmax(axis=1))
    np.testing.assert_array_equal(result.point_far[:, 0], P.argmin(axis=1))


def test_deterministic_for_same_seed(X, result):
    # Test 7.
    again = preprocess(X, D=D, k=K, m=M, seed=SEED)
    np.testing.assert_array_equal(again.R, result.R)
    np.testing.assert_array_equal(again.point_close, result.point_close)
    np.testing.assert_array_equal(again.vector_far, result.vector_far)


def test_different_seed_gives_different_vectors(X, result):
    other = preprocess(X, D=D, k=K, m=M, seed=SEED + 1)
    assert not np.array_equal(other.R, result.R)


def test_random_vectors_are_standard_normal():
    R = random_vectors(2000, 50, np.random.default_rng(0))
    assert R.shape == (2000, 50)
    assert abs(R.mean()) < 0.02
    assert abs(R.std() - 1.0) < 0.02


@pytest.mark.parametrize(
    "kwargs",
    [dict(k=0, m=M), dict(k=D + 1, m=M), dict(k=K, m=0), dict(k=K, m=N + 1), dict(D=0, k=1, m=M)],
    ids=["k0", "k>D", "m0", "m>n", "D0"],
)
def test_invalid_parameters_raise(X, kwargs):
    # Test 8.
    args = dict(D=D, k=K, m=M, seed=SEED)
    args.update(kwargs)
    with pytest.raises(ValueError):
        preprocess(X, **args)


def test_non_unit_rows_raise(X):
    with pytest.raises(ValueError):
        preprocess(X * 2.0, D=D, k=K, m=M, seed=SEED)


def test_duplicate_points_ties_are_deterministic():
    # Test 9. Duplicate rows give exactly tied projections; the lower index must win.
    base = normalize_rows(np.random.default_rng(9).normal(size=(20, 5)))
    X = np.vstack([base, base])  # rows j and j+20 are identical
    a = preprocess(X, D=16, k=2, m=6, seed=1)
    b = preprocess(X, D=16, k=2, m=6, seed=1)
    np.testing.assert_array_equal(a.vector_close, b.vector_close)
    pc, pf, vc, vf = brute_force(X, a.R, 2, 6)
    np.testing.assert_array_equal(a.vector_close, vc)
    np.testing.assert_array_equal(a.vector_far, vf)
    # Identical points must get identical vector lists.
    np.testing.assert_array_equal(a.point_close[:20], a.point_close[20:])
