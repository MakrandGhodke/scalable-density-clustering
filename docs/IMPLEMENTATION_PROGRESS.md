# Implementation progress

Status labels: Verified completed, Implemented but not tested, In progress, Planned, Pending, Incorrect or requiring revision, Unclear due to missing evidence.

| Component | Paper reference | Module | Status | Evidence |
| --- | --- | --- | --- | --- |
| Row normalisation (unit sphere) | Sec. 3.1, input X ⊂ S^(d-1) | `preprocessing.py` | In progress (tests pass, awaiting Makrand review) | `pytest tests/test_preprocessing.py`: 10 passed, 2026-12-15 |
| Cosine distance | Sec. 3.1 | `distances.py` | In progress (tests pass, awaiting Makrand review) | `pytest tests/test_distances.py`: 8 passed, 2026-12-15 |
| Algorithm 2 (preprocessing) | Alg. 2 | `projections.py` | Planned | |
| Lemma 1 numerical check | Lemma 1, App. B.1 | `tests/test_lemma1.py` | Planned | |
| Algorithm 3 (core points) | Alg. 3 | `core_points.py` | Planned | |
| Algorithm 4 (sDBSCAN) | Alg. 4, Alg. 1 | `sdbscan.py` | Planned | |
