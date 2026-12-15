# Decisions

| Date | Decision | Reason |
| --- | --- | --- |
| 2026-11 | Primary paper: sDBSCAN (Xu & Pham, NeurIPS 2024); DBSCAN++ and HDBSCAN as baselines | Density-based, not k-means, as the professor asked |
| 2026-12 | Pure-Python implementation instead of the authors' C++ code | The C++ build failed; team works in Python |
| 2026-12-13 | Team split: Makrand core algorithm, Shreya baselines and metrics, Tamoghna data, experiments, docs; rotate after M1 | Agreed in team |
| 2026-12-13 | Dependencies limited to NumPy, SciPy, scikit-learn, Matplotlib, pytest (pinned) | Reproducibility; nothing else needed |
| 2026-12-13 | Start with dense Gaussian projections (D-02) | Matches Lemma 1; verify correctness before speed |
