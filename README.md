# Estimating high-PM2.5 days at new locations

This project estimates the expected number of days with daily mean PM2.5 strictly above 25 µg/m³ at a new location. It sums daily probabilities for days with available monitoring-network readings. The estimate is retrospective: it uses other stations' measurements from the same day and is not a forecast or a health alert.

## Data and evaluation

The data cover 2012–2019. The 50 reviewed stations are split into 30 training, 10 validation, and 10 test stations. Only training stations supply neighbor measurements. The instructor approved the station-based evaluation design. The same historical years can appear in each split, so the evaluation concerns new locations in that period, not future years. See the notebook for the split-history disclosure.

Days use fixed UTC+2 throughout the year. A daily target or neighbor mean requires at least 36 of 48 half-hour readings. A location-day needs at least one eligible training-network neighbor for prediction. The 36-reading rule is a project choice, not a verified regulatory completeness standard.

The main metric is equal-station covered-day count MAE. For each station-year, compare the sum of predicted probabilities with the observed number of high days over the same covered days. Average absolute errors across years within each station, then average the stations equally. Incomplete years are not annualized.

## Final model and results

The frozen predictor is the CV-selected Random Forest without sigmoid adjustment. It uses median imputation, 100 trees, `max_depth=10`, `min_samples_leaf=5`, and `random_state=42`. Its 10 numeric inputs describe location, season, and PM2.5 and distance for up to three nearest available training stations. Imputed neighbor values do not necessarily describe a real station. Weather is not included.

On validation, count MAE was 21.64 days, compared with 26.86 for training prevalence. A sigmoid adjustment increased MAE to 22.44 days and Brier score from 0.0833 to 0.0855, so the unadjusted forest was retained.

On the 10 final test stations, forest count MAE was **20.52 days**, with a station-bootstrap 95% interval of 12.60 to 29.83. Training prevalence, the nearest-station rule, and regularized logistic regression had MAE of 23.55, 24.61, and 22.55 days respectively. The improvement over prevalence was 3.03 days, or 12.9%, with a paired station-bootstrap 95% interval of -2.74 to 8.41 days. The provisional 20% improvement target was not met. Intervals are uncertain with 10 stations and possible spatial dependence.

The test covered 19013 days across 63 station-years. Station-years had 13 to 365 covered days, with a median of 330. No valid test target day lacked an eligible network reading. This does not establish coverage on days without a valid target. Daily Brier score was 0.0793 and average precision was 0.8269. The 0.5 threshold is used only for diagnostic classification, not the annual count or an operational alert.

The notebook also reports error analysis, SHAP, and an Isolation Forest diagnostic. Two later exploratory experiments reused the previously evaluated test stations: adding an Isolation Forest score as a feature and comparing geographically clustered stations. Neither changed the frozen predictor. These comparisons are not a new independent test.

## Data needed to rerun

Raw inputs are excluded from Git. Place these exact files in `data/raw`:

- `PM25_2012_2019.zip`: download from the [Technion repository](https://github.com/TCEEH/wkNNrImputation). SHA-256: `066f4a509c4b63782b495f0b0746f7a772ae2924341dc8baa0757d93076d96ef`.
- `station_inventory.json`: the saved response from the [government station inventory API](https://data.gov.il/api/3/action/datastore_search?resource_id=782cfb94-ebbd-4f41-aba2-80c298457a58&limit=1000). SHA-256: `c111bad61b099b5b73806d67f7188e02b04b8f32f86e1cbc7afa3d9139085a7b`.

The API can change, so a new response may not match the saved snapshot or reproduce the results. Obtain the exact snapshot from the project authors if the checksum differs. `data/station_matches.csv` contains the tracked, reviewed station mapping. Historical station locations were reviewed. The project author confirmed that the data reuse terms are acceptable.

## Run the project

From the repository root, with Python 3.12.14 and [uv](https://docs.astral.sh/uv/) available:

```sh
uv run --locked python run_checkpoint.py
```

The first run installs the locked dependencies. The command executes `ML_final_project.ipynb` from top to bottom and saves its outputs. Jupyter needs local sockets to start the kernel. Each run adds entries to local `mlflow.db`. The project author reports that the full notebook run finished well under the course's 30-minute limit.

The repository includes `artifacts/mlflow_classification_runs.json`, a read-only export of the latest recorded classification baseline, CV, validation, sigmoid, and diagnostic run parameters and metrics. It does not include the older regression history or MLflow artifacts. The final test and later exploratory results are recorded in the notebook, not in this export. A new notebook run creates its own local MLflow database.

## Saved inference

`artifacts/pm25_predictor.joblib` contains the fitted imputer and classifier, the training station coordinates, feature order, and version information. `artifacts/validation_predictions.csv` contains exported validation predictions. The raw-input feature construction is in `src/features.py`, and the importable predictor is in `src/inference.py`. Load only trusted model files. Python and dependencies are pinned in `.python-version` and `uv.lock`.

Inference requires half-hour readings for the saved training network, with a column for each training station. Timestamps must be timezone-naive and already in fixed UTC+2. The target X/Y must use the inventory's metre-based coordinate reference. Replace the illustrative coordinates and year with the location and calendar year of interest:

```python
import pandas as pd
from src.inference import load_predictor

predictor = load_predictor("artifacts/pm25_predictor.joblib")
raw_path = "data/raw/PM25_2012_2019.zip"
raw_columns = pd.read_csv(raw_path, nrows=0).columns.tolist()
timestamp_column = raw_columns[0]
network_columns = predictor.training_locations.index.tolist()
required_columns = [timestamp_column] + network_columns
network_readings = pd.read_csv(
    raw_path, usecols=required_columns, index_col=0, parse_dates=[0]
)
network_readings = network_readings.loc[:, network_columns]

daily, summary = predictor.predict_year(
    network_readings, x_m=200000.0, y_m=650000.0, year=2017
)
print(summary)
```

The summary gives the expected high-day count for predictable days, predictable and missing day counts, and whether the whole year was predictable. The expected count is missing if no day is predictable. The daily table includes probability and availability for every calendar day.

A previous fresh-process check reproduced all 15285 exported validation probabilities from raw half-hour readings after reloading the saved predictor. Maximum absolute difference was 4.44 × 10⁻¹⁶. To repeat it:

```sh
uv run --locked python verify_inference.py
```

## AI use

OpenAI Codex assisted with code, analysis, explanations, and documentation. The project author is responsible for reviewing and explaining the work and its results.
