import pandas as pd
import pytest

from src.hardening import hardened_predict
from src.schemas import load_dataset


def test_zero_duration_is_handled():
    row = pd.Series(
        {
            "event_type": "face_not_detected",
            "duration_seconds": 0.0,
            "event_count": 1,
            "context": "test",
        }
    )

    assert hardened_predict(row) == "normal"


def test_unknown_event_is_safe():
    row = pd.Series(
        {
            "event_type": "unexpected_event",
            "duration_seconds": 2.0,
            "event_count": 1,
            "context": "unknown",
        }
    )

    assert hardened_predict(row) == "normal"


def test_negative_duration_is_rejected():
    row = pd.DataFrame(
        [
            {
                "event_id": "E9999",
                "candidate_id": "C999",
                "event_type": "face_not_detected",
                "duration_seconds": -1.0,
                "event_count": 1,
                "context": "invalid",
                "ground_truth": "normal",
                "environment": "home",
            }
        ]
    )

    path = "tests/invalid_negative_duration.csv"
    row.to_csv(path, index=False)

    with pytest.raises(ValueError):
        load_dataset(path)


def test_missing_dataset_is_rejected():
    with pytest.raises(FileNotFoundError):
        load_dataset(
            "data/processed/file_that_does_not_exist.csv"
        )