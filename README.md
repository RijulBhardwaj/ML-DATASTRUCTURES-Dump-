# ML + Data Structures Workspace, with a House Price Estimator

**Live app:** [https://rijulbhardwaj-ml-datastructures-dump--streamlit-app-ccr--81eqxg.streamlit.app/](https://rijulbhardwaj-ml-datastructures-dump--streamlit-app-ccr--81eqxg.streamlit.app/)

Calibrated California house-price estimates with honest 80% intervals, explanations, batch CSV scoring and a model card, plus a learning workspace (regression, neural nets, data structures, interview prep).

[![CI](https://github.com/RijulBhardwaj/ml-datastructures-dump-/actions/workflows/ci.yml/badge.svg?branch=ccr-89469e25-qxfhkm)](https://github.com/RijulBhardwaj/ml-datastructures-dump-/actions/workflows/ci.yml)
[![Deploy to Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=RijulBhardwaj/ml-datastructures-dump-&branch=ccr-89469e25-qxfhkm&mainModule=streamlit_app.py)

| Estimate | Model card |
|---|---|
| ![Estimate page](docs/screenshots/estimate.png) | ![Model card page](docs/screenshots/model-card.png) |

## Quick start

```
pip install -r requirements.txt
streamlit run streamlit_app.py
pytest
```

## Deploy

One tap: use the "Deploy to Streamlit" badge above (branch `ccr-89469e25-qxfhkm`, main file `streamlit_app.py`, Python 3.13). No secrets are needed.

## Tests

`pip install pytest && pytest` runs 18 tests (all passing locally); lint with `ruff check .`. CI runs both on every push and pull request.

## House Price Estimator

**Problem.** Give a quick, honest price estimate for a California neighbourhood (census block group) with a
range that says how unsure the model is. **For:** people learning about calibrated regression / model cards.
It is a teaching-grade tool, not an appraisal tool.

### Who it's for

 A buyer's agent, small lender analyst or relocation planner who needs a fast,
explainable sanity check of neighbourhood-level value with an honest uncertainty range, in today's dollars, plus
batch scoring with automatic flags for inputs the model has never seen. Comparable block groups let the user check
the number against real data. Mainstream tools (Zillow/Redfin) publish similar ranges but no comps-vs-model
transparency for their estimates; this one shows its working. Teaching-grade, not an appraisal.

**New in v2:** today's-dollar view (FHFA California HPI x4.26, 1990 Q2 to latest quarter, clearly labelled and
switchable; a statewide ratio, not a current-market model), 5 comparable block groups, interval plot + coloured
effect chart, out-of-range input warnings (single and batch), batch API snippet, SECURITY.md, CI.
Model metrics are unchanged (retrain is deterministic): R2 0.826 before and after.

**Features**
- Form: 8 block-group features, estimate plus 80% interval.
- Per-prediction explanation (occlusion: change vs. replacing each feature by the training median).
- Batch scoring: upload a CSV, download predictions with `pred_low/pred_price/pred_high` (max 50,000 rows).
- Model card with real held-out metrics and global permutation importance.

**How it works.** Three `HistGradientBoostingRegressor` quantile models (10%, 50%, 90%) plus a split-conformal
margin (conformalized quantile regression) so the interval has its nominal coverage on unseen data.
Code: `house_price/` (logic + UI), `streamlit_app.py` (entry), `scripts/train.py` (retrain), `models/` (artifact).

## Metrics

(held-out test split, 4,128 block groups, never used for fitting/calibration; seed 42,
data: `sklearn.datasets.fetch_california_housing`, 1990 census, prices in 1990 USD):

| Metric | Value |
|---|---|
| MAE | $30,344 |
| RMSE | $48,340 |
| R2 | 0.826 |
| Median abs % error | 11.0% |
| 80% interval coverage | 80.0% (mean width $99,856) |

Top permutation importances (MAE increase when shuffled): Latitude (+$60,271), Longitude (+$52,037), MedInc (+$40,839).

**Why the repo's old pickles were not used.** `legacy_models/house_trained_model.pkl` and `trained_model.pkl` are
scikit-learn 1.4.2 GradientBoosting (huber) models over 359 features, saved without training data, code or (for one)
feature names. They cannot be validated or reproduced, and unpickling files across versions is unsafe, so they were
kept untouched and **never loaded**. The app model was retrained from public data; versions are in `models/VERSIONS.txt`.

## Limitations

 1990 data, block-group medians capped at $500,000 (not single houses, not today's prices);
California only; marginal (average) interval coverage; larger errors in expensive areas. Do not use for lending
or appraisal.

**Retrain (optional):** `python scripts/train.py` (needs internet for the dataset).

**Security:** see `SECURITY.md` (old Pinecone key and MySQL password are in git history: rotate them).
Refresh HPI: `curl -sL https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv | grep '^CA,'` (add the header `state,year,quarter,index_nsa`).
Note: the app sets `OMP_NUM_THREADS=1` by default because multi-threaded OpenMP was pathologically slow in containers.

## Data & licences

Training data: `sklearn.datasets.fetch_california_housing` (1990 US census, public), downloaded at retrain time. Inflation factor from the public FHFA House Price Index. Legacy pickles are kept untouched and never loaded.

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
