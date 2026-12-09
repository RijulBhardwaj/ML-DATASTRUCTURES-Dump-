# ML + Data Structures Workspace, with a House Price Estimator

**Live app:** [https://rijulbhardwaj-ml-datastructures-dump--streamlit-app-ccr--81eqxg.streamlit.app/](https://rijulbhardwaj-ml-datastructures-dump--streamlit-app-ccr--81eqxg.streamlit.app/)

Calibrated California house-price estimates with honest 80% intervals, explanations, batch CSV scoring and a model card, plus a learning workspace (regression, neural nets, data structures, interview prep).

[![CI](https://github.com/RijulBhardwaj/ml-datastructures-dump-/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RijulBhardwaj/ml-datastructures-dump-/actions/workflows/ci.yml)
[![Deploy to Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=RijulBhardwaj/ml-datastructures-dump-&branch=main&mainModule=streamlit_app.py)

| Estimate | Model card |
|---|---|
| ![Estimate page](docs/screenshots/estimate.png) | ![Model card page](docs/screenshots/model-card.png) |

## Overview

The repo has two parts: a deployed **House Price Estimator** (a Streamlit app in `house_price/`) and a **learning workspace** of small scripts and notebooks (`learning/`, `data_structures/`, `integrations/`). The estimator gives a quick, honest price estimate for a California neighbourhood (census block group) with a range that says how unsure the model is. It is a teaching-grade tool, not an appraisal tool.

## Features

- **Estimate page:** form with 8 block-group features returning a price estimate plus an 80% interval, an interval plot and a coloured per-feature effect chart.
- **Per-prediction explanation:** occlusion (change versus replacing each feature by the training median), with no SHAP dependency.
- **Comparable block groups:** the 5 nearest real training rows, so the user can check the number against actual data.
- **Today's-dollar view:** the 1990 estimate rescaled by the FHFA California HPI ratio (about 4.26x, 1990 Q2 to the latest quarter), clearly labelled and switchable. It is a statewide ratio, not a current-market model.
- **Out-of-range warnings:** inputs outside the training range are flagged, for single estimates and for each batch row.
- **Batch CSV page:** upload a CSV (max 50,000 rows) and download predictions with `pred_low`, `pred_price` and `pred_high`; includes an API snippet.
- **Model card page:** real held-out metrics and global permutation importance.

## Use cases

- A buyer's agent, small lender analyst or relocation planner who needs a fast, explainable sanity check of neighbourhood-level value with an uncertainty range.
- Batch-scoring a list of block groups and automatically flagging inputs the model has never seen.
- Students learning calibrated regression, conformal prediction and model cards from a worked, tested example.
- A reference for the data-structures, regression and interview-prep scripts in the workspace index below.

## How it works

Three `HistGradientBoostingRegressor` quantile models (10%, 50%, 90%) plus a split-conformal margin (conformalized quantile regression) give the interval its nominal coverage on unseen data.

- `house_price/`: model, features, comparables, inflation adjustment, drift monitor and UI.
- `streamlit_app.py`: entry point with the three pages (Estimate, Batch CSV, Model card).
- `scripts/train.py`: deterministic retrain (needs internet for the dataset).
- `models/`: trained artifact, `metrics.json`, reference data and `VERSIONS.txt`.

## Quick start

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Optional retrain: `python scripts/train.py`.

## Tests and CI

```bash
pip install pytest
pytest
ruff check .
```

18 tests, all passing locally. CI runs tests and lint on every push and pull request.

## Deploy

One tap: use the "Deploy to Streamlit" badge above (branch `main`, main file `streamlit_app.py`, Python 3.13). No secrets are needed.

## Metrics

Held-out test split of 4,128 block groups, never used for fitting or calibration (seed 42). Data: `sklearn.datasets.fetch_california_housing` (1990 census, prices in 1990 USD).

| Metric | Value |
|---|---|
| MAE | $30,344 |
| RMSE | $48,340 |
| R2 | 0.826 |
| Median abs % error | 11.0% |
| 80% interval coverage | 80.0% (mean width $99,856) |

Top permutation importances (MAE increase when shuffled): Latitude (+$60,271), Longitude (+$52,037), MedInc (+$40,839).

## Limitations

- 1990 data; block-group medians capped at $500,000 (not single houses, not today's prices).
- California only; marginal (average) interval coverage; larger errors in expensive areas.
- Do not use for lending or appraisal.
- The old repo pickles `legacy_models/house_trained_model.pkl` and `trained_model.pkl` are scikit-learn 1.4.2 GradientBoosting (huber) models over 359 features, saved without training data, code or (for one) feature names. They cannot be validated or reproduced and unpickling across versions is unsafe, so they are kept untouched and never loaded. The app model was retrained from public data; versions are in `models/VERSIONS.txt`.
- The app sets `OMP_NUM_THREADS=1` by default because multi-threaded OpenMP was pathologically slow in containers.

## Security

See `SECURITY.md`. An old Pinecone key and MySQL password remain in git history and must be rotated. To refresh the HPI data: `curl -sL https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv | grep '^CA,'` (add the header `state,year,quarter,index_nsa`).

## Data and licences

Training data: `sklearn.datasets.fetch_california_housing` (1990 US census, public), downloaded at retrain time. Inflation factor from the public FHFA House Price Index (California rows vendored in `data/fhfa_ca_hpi.csv`). Design decisions and sources: `docs/DECISIONS.md`.

## Workspace index

| Path | What it is |
|---|---|
| `data_structures/python_builtin_structures.py` | Demo of list/tuple/set/dict/str/range/bytes/frozenset operations (tested in `tests/`). Was also duplicated as `Project1.py` (removed, byte-identical). |
| `data_structures/deck_of_cards_sorting.py` | Builds, shuffles and sorts a 52-card deck with pandas (tested). |
| `learning/regression/linear.py` | Simple linear regression with `scipy.stats.linregress`. |
| `learning/regression/linear_advanced.py` | Linear regression on 1M synthetic points with sklearn, MSE/R2 and plots. |
| `learning/regression/polynomial.py` | Degree-3 polynomial fit with R2 and a prediction. |
| `learning/regression/study_time_vs_marks.csv` | Small study-time vs score dataset. |
| `learning/neural_nets/back_propagation_xor.py` | NumPy two-layer network learning XOR by backpropagation. |
| `learning/stats_viz/data_distribution.py` | Histograms of uniform/normal data and scatter plots. |
| `learning/stats_viz/html_requests.html` | Small HTML page demoing HTTP status code responses. |
| `learning/databases/mysql_test.py` | MySQL insert/select demo; reads the password from `MYSQL_PASSWORD`. |
| `learning/notebooks/svm.ipynb` | SVM classification notebook (with outputs). |
| `learning/notebooks/linreg_statistics.ipynb` | Stub: linear regression statistics (empty `read_csv`). |
| `learning/notebooks/regression_logistic.ipynb` | Stub: logistic regression notebook. |
| `learning/notebooks/csv.ipynb` | Stub notebook. `image.png` is an image kept alongside. |
| `learning/interview_prep/main_questions.md` | Worked solutions to 6 classic interview problems (Two Sum, Kadane, ...). |
| `integrations/Pinecone.py` | Pinecone vector DB quickstart. **Reads `PINECONE_API_KEY` from the environment; the old hardcoded key is still in git history and must be revoked (SECURITY.md).** |
| `legacy_models/*.pkl` | Original pickles (sklearn 1.4.2), preserved, not loaded by anything. |

<!-- ai-profile:start -->
## Author

Built by **Rijul Bhardwaj**, AI Engineer at Accion Labs (Bengaluru, India).

[Portfolio](https://personal-website.rijul-ec21.workers.dev/) · [GitHub](https://github.com/RijulBhardwaj) · [LinkedIn](https://www.linkedin.com/in/rijul-bhardwaj-22206629a)

To cite this project, use **Cite this repository** on the GitHub page (from `CITATION.cff`).
<!-- ai-profile:end -->
