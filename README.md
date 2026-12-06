# Daily high-PM2.5 classification checkpoint

From this project folder, run the checkpoint with Python 3.12 and uv:

```sh
uv run --locked python run_checkpoint.py
```

The first run installs the locked dependencies into the project environment. The command executes `ML_final_project.ipynb` from top to bottom and saves its outputs. Jupyter requires local sockets to start the kernel. Each run adds entries to the local `mlflow.db` file.

When running the notebook directly, use the project folder (`ML/ML_Project`) as the working directory.

The two raw inputs are in `data/raw`. `data/station_matches.csv` contains the reviewed station name mapping. The notebook documents the agreed coverage rule, timestamp assumption, validation split, and outstanding source checks. The current test stations were evaluated after the model and protocol were frozen.

The task is being updated to classify daily PM2.5 above 25 µg/m³ and estimate high-pollution day counts by summing daily probabilities. Validation compares observed and predicted counts on covered days, with equal station weight for the main error metric; incomplete years remain partial-year counts. The older `daily_pm25_checkpoint` MLflow experiment contains regression runs from the previous task.

## Data needed to rerun

The raw inputs in `data/raw` are excluded from Git until their redistribution terms are verified. Place these files in `data/raw` before running the notebook:

- `PM25_2012_2019.zip`: the archive from the [Technion repository](https://github.com/TCEEH/wkNNrImputation).
- `station_inventory.json`: the JSON response from the [government station inventory API](https://data.gov.il/api/3/action/datastore_search?resource_id=782cfb94-ebbd-4f41-aba2-80c298457a58&limit=1000).

The inventory is a later snapshot. Historical station locations were reviewed. Both sources' reuse terms still require verification. The original local MLflow database is also excluded pending review; running the notebook creates a new database.

## Model tuning

The notebook tests 11 configurations across logistic regression, Random Forest, and gradient boosting using the same 3 station-aware CV folds. Each fold rebuilds neighbor features from its fitting stations only. Boosting also uses station-aware internal early stopping.

The best settings from each family are refitted on all 30 training stations and compared on the same 10 external validation stations. The notebook saves the search scores, selected settings, validation metrics, and station-level errors. The 10 test stations were reserved until the final frozen-model evaluation. Probability calibration is checked separately below.

## Probability calibration

The notebook compares the CV-selected Random Forest with a sigmoid adjustment fitted using out-of-fold predictions from the 30 training stations. Each fold rebuilds the neighbor network. The adjustment uses unpenalized logistic regression on the forest probabilities.

On external validation, count MAE was 21.64 days before adjustment and 22.44 days after adjustment. Brier score also increased. The original forest remains the preferred candidate. The notebook includes calibration curves, station-level comparisons, and the fitted candidate inference pipeline. Its probability transformer is defined in `src/probability_calibration.py`.

## Required analysis components

- **Error analysis:** station-level count errors, neighbor-distance groups, calendar-month patterns, and a detailed ASHALIM review.
- **Unsupervised analysis:** Isolation Forest fitted on training features only, with validation anomaly groups, class-specific errors, and unusual-case review.

The notebook clearly labels both required components. It uses the preferred Random Forest without sigmoid adjustment. The new analyses explain limitations without changing the classifier, removing observations, or using test stations.

## Saved inference

The notebook saves `artifacts/pm25_predictor.joblib` and validation predictions in `artifacts/validation_predictions.csv`. These files are generated locally. The model contains the fitted imputer and classifier, the 30 training station coordinates, feature order, and version information. Load only model files from a trusted source. The project pins Python 3.12.14 and exact dependency versions.

Inference requires the training network's half-hour readings, with a column for each saved training station. Timestamps must be timezone-naive and already in fixed UTC+2. The target X/Y must use the same metre-based coordinate reference as the station inventory. This is a retrospective estimate for a year whose network readings are available.

For example, in Python from the project folder, replace the illustrative X/Y and year with the location and calendar year of interest:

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

The summary reports the expected number of high-pollution days for predictable days, the number of predictable days, the number of missing days, and whether the whole year was predictable. The expected count is missing if no day is predictable. The daily table includes the probability and availability for each calendar day. The location in the example is illustrative and is not a validated recommendation.

We checked the complete path: **half-hour readings → features → reloaded model → probabilities**. Matching the original validation probabilities shows that the saved inference code reproduces the existing model’s predictions on those cases.

To repeat this check, run:

```sh
uv run --locked python verify_inference.py
```
