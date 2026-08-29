import pandas as pd
import pytest

from src.schemas import load_dataset


DATASET_PATH = "data/processed/evaluation_dataset.csv"


def test_dataset_loads_successfully():
    df = load_dataset(DATASET_PATH)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 240


def test_dataset_contains_expected_labels():
    df = load_dataset(DATASET_PATH)

    assert set(df["ground_truth"].unique()) == {
        "normal",
        "suspicious",
    }


def test_dataset_has_no_missing_required_values():
    df = load_dataset(DATASET_PATH)

    required_columns = [
        "event_id",
        "candidate_id",
        "event_type",
        "duration_seconds",
        "event_count",
        "ground_truth",
    ]

    for column in required_columns:
        assert df[column].notna().all()