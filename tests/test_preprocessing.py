"""Test 1 of the plan: row normalisation onto the unit sphere."""

import numpy as np
import pytest

from sdbscan.preprocessing import normalize_rows


def test_rows_have_unit_norm():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(100, 7)) * rng.uniform(0.01, 100, size=(100, 1))
    U = normalize_rows(X)
    np.testing.assert_allclose(np.linalg.norm(U, axis=1), 1.0, atol=1e-12)


def test_direction_is_kept():
    # Each output row must be a positive multiple of the input row.
    X = np.array([[3.0, 4.0], [0.0, -2.0], [1.0, 1.0]])
    expected = np.array([[0.6, 0.8], [0.0, -1.0], [1 / np.sqrt(2), 1 / np.sqrt(2)]])
    np.testing.assert_allclose(normalize_rows(X), expected, atol=1e-12)


def test_already_unit_rows_unchanged():
    X = np.eye(4)
    np.testing.assert_array_equal(normalize_rows(X), X)


def test_input_not_mutated():
    X = np.array([[3.0, 4.0], [1.0, 0.0]])
    X_copy = X.copy()
    normalize_rows(X)
    np.testing.assert_array_equal(X, X_copy)


def test_integer_input_returns_float64():
    U = normalize_rows([[3, 4], [0, 5]])
    assert U.dtype == np.float64
    np.testing.assert_allclose(U, [[0.6, 0.8], [0.0, 1.0]])


@pytest.mark.parametrize(
    "X",
    [
        np.array([[1.0, 2.0], [0.0, 0.0]]),  # zero row
        np.array([[1.0, np.nan]]),  # NaN
        np.array([[np.inf, 1.0]]),  # inf
        np.array([1.0, 2.0]),  # 1-D
        np.empty((0, 3)),  # no rows
    ],
    ids=["zero_row", "nan", "inf", "one_dim", "empty"],
)
def test_invalid_input_raises(X):
    with pytest.raises(ValueError):
        normalize_rows(X)
