"""Verify exported validation probabilities in a fresh Python process."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.inference import load_predictor


def main():
    root = Path(__file__).resolve().parent
    artifact_path = root / "artifacts" / "pm25_predictor.joblib"
    predictions_path = root / "artifacts" / "validation_predictions.csv"
    readings_path = root / "data" / "raw" / "PM25_2012_2019.zip"
    for path in [artifact_path, predictions_path, readings_path]:
        assert path.is_file(), f"Expected verification input {path}. File not found."

    predictor = load_predictor(artifact_path)
    exported = pd.read_csv(predictions_path, parse_dates=["day"])
    expected_columns = ["station", "day", "x_m", "y_m", "probability"]
    assert exported.columns.tolist() == expected_columns, (
        f"Expected exported columns {expected_columns}. Found {exported.columns.tolist()}."
    )
    assert not exported.empty, "Expected exported validation predictions. Found none."
    duplicate_count = exported.duplicated(["station", "day"]).sum()
    assert duplicate_count == 0, (
        f"Expected one prediction per station-day. Found {duplicate_count} duplicates."
    )
    validation_stations = set(exported["station"])
    network_stations = predictor.training_locations.index.tolist()
    overlap = validation_stations.intersection(network_stations)
    assert not overlap, (
        f"Expected validation stations outside the saved training network. Found {overlap}."
    )
    raw_columns = pd.read_csv(readings_path, nrows=0).columns.tolist()
    missing_columns = set(network_stations) - set(raw_columns)
    assert not missing_columns, (
        f"Expected all saved training stations in the raw readings. Missing {missing_columns}."
    )
    timestamp_column = raw_columns[0]
    required_columns = [timestamp_column] + network_stations
    readings = pd.read_csv(
        readings_path, usecols=required_columns, index_col=0, parse_dates=[0]
    )
    network_readings = readings.loc[:, network_stations]
    exported["year"] = exported["day"].dt.year
    total_verified = 0
    maximum_difference = 0.0
    groups = exported.groupby(["station", "year"], sort=False)
    for (station, year), group in groups:
        coordinates = group[["x_m", "y_m"]].drop_duplicates()
        assert len(coordinates) == 1, (
            f"Expected one X/Y location for {station}. Found {len(coordinates)}."
        )
        x_m = coordinates.iloc[0]["x_m"]
        y_m = coordinates.iloc[0]["y_m"]
        daily, summary = predictor.predict_year(network_readings, x_m, y_m, year)
        requested_days = pd.DatetimeIndex(group["day"])
        reconstructed = daily.reindex(requested_days)
        assert reconstructed["predictable"].fillna(False).all(), (
            f"Expected all exported days to be predictable for {station} in {year}."
        )
        actual = reconstructed["probability"].to_numpy()
        expected = group["probability"].to_numpy()
        differences = np.abs(actual - expected)
        group_maximum = float(differences.max())
        maximum_difference = max(maximum_difference, group_maximum)
        np.testing.assert_allclose(
            actual, expected, rtol=0, atol=1e-12,
            err_msg=f"Reloaded raw-input predictions differ for {station} in {year}.",
        )
        assert summary["predictable_days"] + summary["missing_days"] == len(daily), (
            f"Expected every calendar day counted for {station} in {year}."
        )
        total_verified += len(group)
    assert total_verified == len(exported), (
        f"Expected {len(exported)} verified predictions. Found {total_verified}."
    )
    print(
        f"Verified {total_verified} exported validation predictions for "
        f"{len(validation_stations)} stations in a fresh process. "
        f"Maximum absolute difference: {maximum_difference:.2e}."
    )


if __name__ == "__main__":
    main()
