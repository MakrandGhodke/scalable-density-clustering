"""Test 2 of the plan: cosine distance."""

import numpy as np
import pytest
from scipy.spatial.distance import cdist

from sdbscan.distances import cosine_distance
from sdbscan.preprocessing import normalize_rows


@pytest.fixture
def unit_data():
    rng = np.random.default_rng(1)
    X = normalize_rows(rng.normal(size=(50, 8)))
    Q = normalize_rows(rng.normal(size=(30, 8)))
    return X, Q


def test_matches_scipy(unit_data):
    # Independent reference: SciPy's cosine distance, 1 - x.q / (|x||q|).
    X, Q = unit_data
    np.testing.assert_allclose(cosine_distance(X, Q), cdist(X, Q, "cosine"), atol=1e-12)


def test_shape(unit_data):
    X, Q = unit_data
    assert cosine_distance(X, Q).shape == (50, 30)
    assert cosine_distance(X, Q[0]).shape == (50, 1)


def test_self_distance_is_zero(unit_data):
    X, _ = unit_data
    np.testing.assert_allclose(np.diag(cosine_distance(X, X)), 0.0, atol=1e-12)


def test_symmetric(unit_data):
    X, Q = unit_data
    np.testing.assert_allclose(cosine_distance(X, Q), cosine_distance(Q, X).T, atol=1e-15)


def test_known_values():
    e1, e2 = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    assert cosine_distance(e1, e2)[0, 0] == pytest.approx(1.0)  # orthogonal
    assert cosine_distance(e1, -e1)[0, 0] == pytest.approx(2.0)  # opposite
    assert cosine_distance(e1, e1)[0, 0] == pytest.approx(0.0)  # identical


def test_range(unit_data):
    X, Q = unit_data
    D = cosine_distance(X, Q)
    assert D.min() >= 0.0 and D.max() <= 2.0


def test_relation_to_euclidean(unit_data):
    # On the unit sphere: ||x - q||^2 = 2 * (1 - x.q).
    X, Q = unit_data
    np.testing.assert_allclose(cdist(X, Q, "sqeuclidean"), 2 * cosine_distance(X, Q), atol=1e-12)


def test_dimension_mismatch_raises():
    with pytest.raises(ValueError):
        cosine_distance(np.ones((2, 3)), np.ones((2, 4)))
