"""Save the trained PM2.5 model and predict for a new location."""

import platform
from numbers import Integral

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn

from src.features import (
    add_ranked_neighbor_features,
    make_location_day_features,
    order_network_by_location,
)


def runtime_versions():
    versions = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit-learn": sklearn.__version__,
        "scipy": scipy.__version__,
        "joblib": joblib.__version__,
    }

    return versions


class PM25Predictor:
    """Predict using the fitted training pipeline and its monitoring network."""

    def __init__(self, fitted_pipeline, training_locations, feature_columns):
        self.pipeline = fitted_pipeline
        self.training_locations = training_locations.loc[:, ["X", "Y"]].copy()
        self.feature_columns = list(feature_columns)
        self.target_threshold_ug_m3 = 25.0
        self.minimum_half_hour_readings = 36
        self.time_convention = "fixed UTC+2"
        self.versions = runtime_versions()
        assert self.training_locations.index.is_unique, (
            "Expected unique training station names in the model. Found duplicates."
        )
        coordinates = self.training_locations.to_numpy(dtype=float)
        assert np.isfinite(coordinates).all(), (
            "Expected finite training station X/Y coordinates. Found invalid values."
        )
        fitted_names = list(self.pipeline.feature_names_in_)
        assert self.feature_columns == fitted_names, (
            f"Expected pipeline feature order {fitted_names}. "
            f"Found {self.feature_columns}."
        )

    def validate_readings(self, readings):
        assert isinstance(readings, pd.DataFrame), (
            f"Expected a DataFrame of half-hour readings. Found {type(readings).__name__}."
        )
        assert isinstance(readings.index, pd.DatetimeIndex), (
            "Expected a DatetimeIndex of fixed UTC+2 timestamps. "
            f"Found {type(readings.index).__name__}."
        )
        assert readings.index.tz is None, (
            "Expected timezone-naive timestamps already in fixed UTC+2. "
            f"Found timezone {readings.index.tz}."
        )
        assert not readings.index.hasnans and readings.index.is_unique, (
            "Expected unique non-missing half-hour timestamps. "
            f"Found {readings.index.isna().sum()} missing and "
            f"{readings.index.duplicated().sum()} duplicate timestamps."
        )
        aligned_time = (readings.index.minute.isin([0, 30]))
        aligned_time &= readings.index.second == 0
        aligned_time &= readings.index.microsecond == 0
        aligned_time &= readings.index.nanosecond == 0
        assert aligned_time.all(), (
            "Expected timestamps exactly on the hour or half-hour. "
            f"Found {(~aligned_time).sum()} invalid timestamps."
        )
        assert readings.columns.is_unique, (
            "Expected unique network station columns. Found duplicates."
        )
        expected = set(self.training_locations.index)
        observed = set(readings.columns)
        assert observed == expected, (
            "Expected exactly the saved training network station columns. "
            f"Missing {sorted(expected - observed)}. Extra {sorted(observed - expected)}."
        )
        non_numeric = readings.select_dtypes(exclude="number").columns.tolist()
        assert not non_numeric, (
            f"Expected numeric station readings. Non-numeric columns: {non_numeric}."
        )
        values = readings.to_numpy(dtype=float, na_value=np.nan)
        assert not np.isinf(values).any(), (
            "Expected finite readings or missing values. Found infinite readings."
        )

    def daily_network_means(self, readings, year):
        start = pd.Timestamp(year=int(year), month=1, day=1)
        end = start + pd.DateOffset(years=1)
        selected = readings.loc[(readings.index >= start) & (readings.index < end)]
        half_hour_index = pd.date_range(start, end, freq="30min", inclusive="left")
        selected = selected.reindex(half_hour_index)
        counts = selected.resample("D").count()
        means = selected.resample("D").mean()
        means = means.where(counts >= self.minimum_half_hour_readings)

        return means

    def make_features(self, daily_means, x_m, y_m):
        target_location = pd.Series({"X": x_m, "Y": y_m}, dtype=float)
        distances, ordered_stations = order_network_by_location(
            target_location, self.training_locations.index, self.training_locations
        )
        ordered_values = daily_means.loc[:, ordered_stations].to_numpy()
        ordered_distances = distances.loc[ordered_stations].to_numpy()
        features = make_location_day_features(daily_means.index, x_m, y_m)
        features = add_ranked_neighbor_features(
            features, ordered_values, ordered_distances
        )
        features = features.loc[:, self.feature_columns]

        return features

    def predict_year(self, readings, x_m, y_m, year):
        """Return daily probabilities and the expected count for predictable days.

        Timestamps must be timezone-naive fixed UTC+2. Coordinates use the same
        metre-based X/Y reference as the supplied station inventory. Values are
        half-hourly PM2.5 readings for exactly the saved training stations.
        """
        self.validate_readings(readings)
        assert isinstance(year, Integral) and not isinstance(year, bool), (
            f"Expected an integer calendar year. Found {year!r}."
        )
        assert 1678 <= year <= 2261, (
            f"Expected a year between 1678 and 2261. Found {year}."
        )
        coordinates = np.asarray([x_m, y_m], dtype=float)
        assert np.isfinite(coordinates).all(), (
            f"Expected finite X/Y coordinates in metres. Found {coordinates}."
        )
        daily_means = self.daily_network_means(readings, year)
        features = self.make_features(daily_means, x_m, y_m)
        predictable = features["neighbor_1_pm25"].notna()
        daily_result = pd.DataFrame(index=features.index)
        daily_result.index.name = "day"
        daily_result["predictable"] = predictable
        daily_result["probability"] = np.nan
        if predictable.any():
            class_labels = list(self.pipeline.classes_)
            assert 1 in class_labels, (
                f"Expected class 1 in the fitted model. Found {class_labels}."
            )
            class_index = class_labels.index(1)
            available_features = features.loc[predictable]
            probabilities = self.pipeline.predict_proba(available_features)
            daily_result.loc[predictable, "probability"] = probabilities[:, class_index]
        predictable_days = int(predictable.sum())
        missing_days = len(daily_result) - predictable_days
        expected_count = daily_result["probability"].sum(min_count=1)
        summary = {
            "year": int(year),
            "expected_high_days": float(expected_count),
            "predictable_days": predictable_days,
            "missing_days": missing_days,
            "full_year": missing_days == 0,
        }

        return daily_result, summary


def save_predictor(predictor, path):
    joblib.dump(predictor, path)


def load_predictor(path):
    """Load only a trusted artifact and require the training package versions."""
    predictor = joblib.load(path)
    assert isinstance(predictor, PM25Predictor), (
        f"Expected a PM25Predictor artifact. Found {type(predictor).__name__}."
    )
    current_versions = runtime_versions()
    assert predictor.versions == current_versions, (
        f"Expected training environment {predictor.versions}. "
        f"Found {current_versions}. Use the locked project environment."
    )

    return predictor
