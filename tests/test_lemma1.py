"""Step 5: numerical check of Lemma 1 (Xu & Pham 2024, Eq. 1, proof in App. B.1).

Setup: unit vectors q and x with x . q = rho. In each trial draw D fresh Gaussian
vectors, let r* = argmax_i q . r_i, and record Q1 = q . r* and X1 = x . r*.

App. B.1 gives, for finite D (concomitants of order statistics):
    E[X1]   = rho * E[Q1]
    Var[X1] = 1 - rho^2 + rho^2 * Var[Q1]
The paper's limit E[Q1] -> sqrt(2 ln D) only holds as D -> infinity. At D = 1024
it is still clearly off (about 3.25 vs 3.72), so we assert the finite-D form and
only report the limit.

Furthest vector (smallest q . r_i): by symmetry -X is distributed like X.
"""

import numpy as np
import pytest

from sdbscan.projections import random_vectors

DIM, D, TRIALS, SEED = 64, 1024, 2000, 20261215


def simulate(rho, furthest=False, trials=TRIALS, d=DIM, D=D, seed=SEED):
    """Return arrays (Q1, X1), one entry per trial."""
    rng = np.random.default_rng(seed)
    q = np.zeros(d)
    q[0] = 1.0
    x = np.zeros(d)
    x[0], x[1] = rho, np.sqrt(1.0 - rho**2)  # unit vector with x . q = rho
    Q1 = np.empty(trials)
    X1 = np.empty(trials)
    for t in range(trials):
        R = random_vectors(D, d, rng)
        proj_q = R @ q
        i = proj_q.argmin() if furthest else proj_q.argmax()
        sign = -1.0 if furthest else 1.0  # mirror the furthest case onto the closest one
        Q1[t] = sign * proj_q[i]
        X1[t] = sign * (R[i] @ x)
    return Q1, X1


@pytest.mark.slow
@pytest.mark.parametrize("furthest", [False, True], ids=["closest", "furthest"])
@pytest.mark.parametrize("rho", [0.9, 0.5, 0.0])
def test_lemma1_finite_D_form(rho, furthest):
    Q1, X1 = simulate(rho, furthest)

    # Mean: X1 - rho*Q1 has mean 0 and variance 1 - rho^2, so test it with 4 standard errors.
    resid = X1 - rho * Q1
    se = np.sqrt(max(1.0 - rho**2, 1e-12) / TRIALS)
    assert abs(resid.mean()) < 4 * se

    # Variance within 10% of the App. B.1 formula.
    predicted = 1.0 - rho**2 + rho**2 * Q1.var()
    assert X1.var() == pytest.approx(predicted, rel=0.10)


@pytest.mark.slow
def test_projection_order_follows_inner_product():
    # Meaning of the lemma: on r*, points with larger x . q get larger projections on average.
    means = [simulate(rho, trials=500)[1].mean() for rho in (0.0, 0.5, 0.9)]
    assert means[0] < means[1] < means[2]


@pytest.mark.slow
def test_report_limit_form(capsys):
    # Reported, not asserted: the asymptotic value overestimates E[Q1] at D = 1024.
    Q1, _ = simulate(0.5)
    limit = np.sqrt(2 * np.log(D))
    with capsys.disabled():
        print(f"\nE[Q1] = {Q1.mean():.3f}   sqrt(2 ln D) = {limit:.3f}   gap = {limit - Q1.mean():.3f}")
    assert Q1.mean() < limit  # the finite-D mean sits below the limit
