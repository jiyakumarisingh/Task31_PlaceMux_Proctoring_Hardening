import pandas as pd


# Events that the baseline considers suspicious immediately.
BASELINE_SUSPICIOUS_EVENTS = {
    "face_not_detected",
    "looking_away",
    "multiple_faces",
    "tab_switch",
    "speech_detected",
    "audio_anomaly",
}


def baseline_predict(row: pd.Series) -> str:
    """
    Apply the simple baseline proctoring rule.

    Any event in BASELINE_SUSPICIOUS_EVENTS is immediately
    classified as suspicious.
    """

    event_type = str(row["event_type"]).strip().lower()

    if event_type in BASELINE_SUSPICIOUS_EVENTS:
        return "suspicious"

    return "normal"


def add_baseline_predictions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add baseline predictions to a copy of the dataset.
    """

    result = df.copy()

    result["baseline_prediction"] = result.apply(
        baseline_predict,
        axis=1,
    )

    return result


def baseline_summary(df: pd.DataFrame) -> dict:
    """
    Return basic baseline prediction statistics.
    """

    predictions = df["baseline_prediction"]

    return {
        "total_events": len(df),
        "predicted_suspicious": int(
            (predictions == "suspicious").sum()
        ),
        "predicted_normal": int(
            (predictions == "normal").sum()
        ),
    }