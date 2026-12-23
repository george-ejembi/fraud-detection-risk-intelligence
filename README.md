# Financial Fraud Detection and Transaction Risk Intelligence

Fraud probability scoring, anomaly detection, relationship analysis and
explainable predictions on the IEEE-CIS Fraud Detection dataset.

> **Status:** Phase 1, repository setup. No models or results yet.

## Problem

Fraud is rare (about 3.5% of transactions in this dataset), so accuracy is
misleading. The system must catch fraud while limiting false alarms, explain
each score and respond quickly enough for near-real-time use.

## Approach

| Component | Purpose |
|---|---|
| ETL and validation | Join transaction and identity data, enforce schema |
| Supervised models | Predict fraud probability |
| Anomaly detection | Flag unusual transaction behaviour |
| Behavioural profiling | Compare a transaction with an entity's past activity |
| Entity resolution and graph analysis | Link proxy accounts, devices and transactions |
| Explainability | Show the factors behind each score |
| Serving | FastAPI, Streamlit and Docker |

Evaluation uses a chronologically separated test set. All behavioural and graph
features use only information available before the scored transaction.

## Targets

These are engineering targets, not achieved results.

| Metric | Target |
|---|---|
| Precision | >= 85% |
| Recall | >= 80% |
| F1-score | >= 0.82 |
| PR-AUC | Measurable improvement over baseline |
| False positive rate | As low as possible without compromising detection |
| Inference latency | < 200 ms per transaction |

## Structure

```text
configs/     Project settings
dashboard/   Streamlit monitoring app
data/        Raw, interim and processed data (not tracked)
docs/        Design notes
models/      Saved model artifacts (not tracked)
notebooks/   Exploration
reports/     Metrics and figures
scripts/     Train and predict entry points
src/         Pipeline, modelling and API code
tests/       Unit tests
```

## Setup

Environment instructions will be added in Phase 3.

The data is not included in this repository. Accept the rules on the
[competition page](https://www.kaggle.com/competitions/ieee-fraud-detection/data),
then download the files into `data/raw/`.

## Results

| Model | Precision | Recall | F1 | PR-AUC | FPR | Latency |
|---|---|---|---|---|---|---|
| Pending | - | - | - | - | - | - |

## Roadmap

- [x] Phase 1: Repository setup
- [x] Phase 2: Project structure
- [x] Phase 3: Dependencies
- [x] Phase 4: Data and EDA
- [ ] Phase 5: Feature engineering and modeling
- [ ] Phase 6: Evaluation and explainability
- [ ] Phase 7: Productionization
- [ ] Phase 8: Documentation and release

## License

MIT for the code. The dataset is governed by the Kaggle competition rules.