# Experiment log

One row per run. Record enough to rerun it.

| Date | Command | Seed | Config / parameters | Versions | Result |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15 | `pytest tests/test_lemma1.py` (helper `simulate` in that file) | 20261215 | d=64, D=1024, 2000 trials per row, x.q = rho | Python 3.13, numpy 2.5.5 | E[Q1] = 3.252 (closest), 3.237 (furthest) vs sqrt(2 ln D) = 3.723: the limit form does not hold at D=1024. Finite-D form (App. B.1) holds: rho=0.9 mean(X1) 2.919 vs rho*E[Q1] 2.927, Var 0.303 vs 0.293; rho=0.5: 1.611 vs 1.626, Var 0.799 vs 0.782; rho=0: -0.017 vs 0, Var 1.011 vs 1.000. All 8 tests pass |
