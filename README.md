# scalable-density-clustering

Pure-Python reproduction of sDBSCAN (Xu & Pham, NeurIPS 2024) for the TU Darmstadt Practical Lab on Systems and AI Security.

Team: Makrand Ghodke (core algorithm), Shreya Mankar (baselines, metrics), Tamoghna Pal (data, experiments, docs).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the tests

```bash
pytest                 # everything
pytest -m "not slow"   # skip the statistical Lemma 1 check
```

## Layout

| Path | Contents |
| --- | --- |
| `src/sdbscan/` | Our implementation, one module per paper component |
| `tests/` | pytest tests, one file per module |
| `baseline/` | DBSCAN, HDBSCAN, DBSCAN++ |
| `experiments/` | Reproducible experiment scripts |
| `config/` | JSON experiment configs |
| `docs/` | Project tracking: status, progress, deviations, experiments, decisions, TODO |
