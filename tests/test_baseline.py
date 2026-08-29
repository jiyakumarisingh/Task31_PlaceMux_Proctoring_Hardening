import pandas as pd

from src.baseline import (
    add_baseline_predictions,
    baseline_predict,
)


def test_baseline_flags_known_suspicious_event():
    row = pd.Series(
        {
            "event_type": "tab_switch",
            "duration_seconds": 1.0,
            "event_count": 1,
        }
    )

    assert baseline_predict(row) == "suspicious"


def test_baseline_keeps_unknown_event_normal():
    row = pd.Series(
        {
            "event_type": "unknown_event",
            "duration_seconds": 1.0,
            "event_count": 1,
        }
    )

    assert baseline_predict(row) == "normal"


def test_baseline_adds_prediction_column():
    df = pd.DataFrame(
        [
            {
                "event_type": "tab_switch",
                "duration_seconds": 1.0,
                "event_count": 1,
            },
            {
                "event_type": "camera_freeze",
                "duration_seconds": 1.0,
                "event_count": 1,
            },
        ]
    )

    result = add_baseline_predictions(df)

    assert "baseline_prediction" in result.columns
    assert len(result) == 2