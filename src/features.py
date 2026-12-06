"""Feature construction shared by training and prediction."""

import numpy as np
import pandas as pd


def make_location_day_features(days, x_m, y_m):
    frame = pd.DataFrame(index=days)
    frame["x_km"] = x_m / 1000
    frame["y_km"] = y_m / 1000
    day_angle = 2 * np.pi * (frame.index.dayofyear - 1) / 365.25
    frame["season_sin"] = np.sin(day_angle)
    frame["season_cos"] = np.cos(day_angle)

    return frame


def order_network_by_location(target_location, network_stations, locations):
    network_names = list(network_stations)
    assert network_names, "Expected at least one network station. Found none."
    network_locations = locations.loc[network_names, ["X", "Y"]].astype(float)
    coordinate_differences = network_locations - target_location
    squared_differences = coordinate_differences ** 2
    squared_distances = squared_differences.sum(axis=1)
    distances = np.sqrt(squared_distances) / 1000
    ordered_distances = distances.sort_values()
    ordered_stations = ordered_distances.index.tolist()

    return distances, ordered_stations


def order_network_stations(target_station, network_stations, locations):
    target_location = locations.loc[target_station, ["X", "Y"]].astype(float)
    network_names = [name for name in network_stations if name != target_station]
    distances, ordered_stations = order_network_by_location(
        target_location, network_names, locations
    )

    return target_location, distances, ordered_stations


def add_ranked_neighbor_features(frame, ordered_values, ordered_distances):
    available = ~np.isnan(ordered_values)
    available_rank = np.cumsum(available, axis=1)
    row_count = len(frame)
    row_indices = np.arange(row_count)

    for rank in range(1, 4):
        selection = available & (available_rank == rank)
        has_neighbor = selection.any(axis=1)
        neighbor_indices = selection.argmax(axis=1)
        neighbor_values = ordered_values[row_indices, neighbor_indices]
        neighbor_distances = ordered_distances[neighbor_indices]
        frame[f"neighbor_{rank}_pm25"] = np.where(
            has_neighbor, neighbor_values, np.nan
        )
        frame[f"neighbor_{rank}_distance_km"] = np.where(
            has_neighbor, neighbor_distances, np.nan
        )

    return frame
