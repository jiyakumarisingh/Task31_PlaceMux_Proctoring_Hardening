import pandas as pd


# Thresholds used by the initial hardening rules.
FACE_ABSENCE_THRESHOLD = 8.0
LOOKING_AWAY_DURATION_THRESHOLD = 10.0
TAB_SWITCH_COUNT_THRESHOLD = 3
TAB_SWITCH_DURATION_THRESHOLD = 10.0
MULTIPLE_FACE_DURATION_THRESHOLD = 5.0
AUDIO_ANOMALY_DURATION_THRESHOLD = 8.0
SPEECH_COUNT_THRESHOLD = 3
SPEECH_DURATION_THRESHOLD = 8.0


def hardened_predict(row: pd.Series) -> str:
    """
    Apply context-aware proctoring hardening rules.

    The goal is to avoid treating every isolated or short-lived
    event as suspicious while retaining detection of persistent
    or repeated suspicious behaviour.
    """

    event_type = str(row["event_type"]).strip().lower()

    duration = float(row["duration_seconds"])
    event_count = int(row["event_count"])
    context = str(row["context"]).strip().lower()

    # ---------------------------------------------------------
    # Face not detected
    # ---------------------------------------------------------
    if event_type == "face_not_detected":
        if duration >= FACE_ABSENCE_THRESHOLD:
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Looking away
    # ---------------------------------------------------------
    if event_type == "looking_away":
        if duration >= LOOKING_AWAY_DURATION_THRESHOLD:
            return "suspicious"

        if event_count >= 6:
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Tab switching
    # ---------------------------------------------------------
    if event_type == "tab_switch":
        if (
            event_count >= TAB_SWITCH_COUNT_THRESHOLD
            and duration >= TAB_SWITCH_DURATION_THRESHOLD
        ):
            return "suspicious"

        # Repeated navigation can still be suspicious when
        # the context explicitly indicates external navigation.
        if (
            event_count >= 5
            and "external" in context
        ):
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Multiple faces
    # ---------------------------------------------------------
    if event_type == "multiple_faces":
        if duration >= MULTIPLE_FACE_DURATION_THRESHOLD:
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Audio anomaly
    # ---------------------------------------------------------
    if event_type == "audio_anomaly":
        if duration >= AUDIO_ANOMALY_DURATION_THRESHOLD:
            return "suspicious"

        if event_count >= 5:
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Speech detected
    # ---------------------------------------------------------
    if event_type == "speech_detected":
        if (
            event_count >= SPEECH_COUNT_THRESHOLD
            and duration >= SPEECH_DURATION_THRESHOLD
        ):
            return "suspicious"

        return "normal"

    # ---------------------------------------------------------
    # Microphone noise
    # ---------------------------------------------------------
    if event_type == "microphone_noise":
        # Background microphone noise is not treated as
        # suspicious by itself.
        return "normal"

    # ---------------------------------------------------------
    # Camera freeze
    # ---------------------------------------------------------
    if event_type == "camera_freeze":
        # Short camera/network interruptions are tolerated.
        return "normal"

    # ---------------------------------------------------------
    # Unknown event
    # ---------------------------------------------------------
    return "normal"


def add_hardened_predictions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add hardened predictions to a copy of the dataset.
    """

    result = df.copy()

    result["hardened_prediction"] = result.apply(
        hardened_predict,
        axis=1,
    )

    return result


def hardening_summary(df: pd.DataFrame) -> dict:
    """
    Return basic hardened prediction statistics.
    """

    predictions = df["hardened_prediction"]

    return {
        "total_events": len(df),
        "predicted_suspicious": int(
            (predictions == "suspicious").sum()
        ),
        "predicted_normal": int(
            (predictions == "normal").sum()
        ),
    }