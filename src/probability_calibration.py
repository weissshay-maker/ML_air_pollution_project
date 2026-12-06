"""Probability features for the fitted forest and sigmoid inference pipeline."""

import numpy as np


def positive_probability_features(features, classifier):
    """Return the fitted classifier's class-1 probability as one feature."""
    positive_class_mask = classifier.classes_ == 1
    positive_class_indices = np.flatnonzero(positive_class_mask)
    positive_class_count = len(positive_class_indices)
    assert positive_class_count == 1, (
        "Expected exactly one class-1 probability column. "
        f"Found classes {classifier.classes_}."
    )
    class_probabilities = classifier.predict_proba(features)
    probability_features = class_probabilities[:, positive_class_indices]

    return probability_features
