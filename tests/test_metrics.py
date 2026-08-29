import pandas as pd

from src.metrics import calculate_metrics


def test_perfect_predictions():
    y_true = pd.Series(
        ["normal", "normal", "suspicious", "suspicious"]
    )

    y_pred = pd.Series(
        ["normal", "normal", "suspicious", "suspicious"]
    )

    metrics = calculate_metrics(y_true, y_pred)

    assert metrics["accuracy"] == 1.0
    assert metrics["precision"] == 1.0
    assert metrics["recall"] == 1.0
    assert metrics["false_positive_rate"] == 0.0


def test_false_positive_rate():
    y_true = pd.Series(
        ["normal", "normal", "suspicious", "suspicious"]
    )

    y_pred = pd.Series(
        ["suspicious", "normal", "suspicious", "suspicious"]
    )

    metrics = calculate_metrics(y_true, y_pred)

    assert metrics["false_positives"] == 1
    assert metrics["true_negatives"] == 1
    assert metrics["false_positive_rate"] == 0.5