from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "event_id",
    "candidate_id",
    "event_type",
    "duration_seconds",
    "event_count",
    "context",
    "ground_truth",
    "environment",
}


def load_dataset(file_path: str | Path) -> pd.DataFrame:
    """Load and validate the proctoring dataset."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Dataset is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    if df.empty:
        raise ValueError("Dataset is empty.")

    if df["event_id"].isna().any():
        raise ValueError("event_id contains missing values.")

    if df["candidate_id"].isna().any():
        raise ValueError("candidate_id contains missing values.")

    if df["event_type"].isna().any():
        raise ValueError("event_type contains missing values.")

    if (df["duration_seconds"] < 0).any():
        raise ValueError("duration_seconds cannot be negative.")

    if (df["event_count"] <= 0).any():
        raise ValueError("event_count must be greater than zero.")

    valid_labels = {"normal", "suspicious"}

    invalid_labels = (
        set(df["ground_truth"].dropna().unique()) - valid_labels
    )

    if invalid_labels:
        raise ValueError(
            f"Invalid ground_truth labels found: "
            f"{sorted(invalid_labels)}"
        )

    return df


def dataset_summary(df: pd.DataFrame) -> dict:
    """Return a compact dataset summary."""

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "normal_events": int(
            (df["ground_truth"] == "normal").sum()
        ),
        "suspicious_events": int(
            (df["ground_truth"] == "suspicious").sum()
        ),
        "event_types": sorted(
            df["event_type"].unique().tolist()
        ),
    }