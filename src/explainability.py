import pandas as pd


def explain_prediction(
    row: pd.Series,
    prediction_column: str = "hardened_prediction",
) -> dict:
    """
    Generate a plain-English explanation for a proctoring decision.
    """

    event_type = str(row["event_type"]).strip().lower()
    duration = float(row["duration_seconds"])
    event_count = int(row["event_count"])
    context = str(row["context"]).strip()

    prediction = str(row[prediction_column]).strip().lower()

    if prediction == "suspicious":
        decision = "SUSPICIOUS"
    else:
        decision = "NORMAL"

    reason = _build_reason(
        event_type=event_type,
        duration=duration,
        event_count=event_count,
        context=context,
        prediction=prediction,
    )

    return {
        "candidate_id": str(row["candidate_id"]),
        "event_id": str(row["event_id"]),
        "event_type": event_type,
        "duration_seconds": duration,
        "event_count": event_count,
        "context": context,
        "decision": decision,
        "reason": reason,
    }


def _build_reason(
    event_type: str,
    duration: float,
    event_count: int,
    context: str,
    prediction: str,
) -> str:
    """Build a human-readable explanation."""

    if event_type == "face_not_detected":
        if prediction == "suspicious":
            return (
                f"Face absence lasted {duration:.1f} seconds, "
                "which exceeded the configured persistence threshold."
            )

        return (
            f"Face absence lasted only {duration:.1f} seconds "
            "and did not exceed the persistence threshold."
        )

    if event_type == "looking_away":
        if prediction == "suspicious":
            return (
                f"Off-screen gaze persisted for {duration:.1f} seconds "
                f"across {event_count} detected event(s), indicating "
                "sustained behaviour rather than a brief glance."
            )

        return (
            f"Looking-away behaviour lasted only {duration:.1f} seconds "
            "and was not persistent enough to be treated as suspicious."
        )

    if event_type == "tab_switch":
        if prediction == "suspicious":
            return (
                f"Tab switching occurred {event_count} times over "
                f"{duration:.1f} seconds, exceeding the configured "
                "repetition and duration conditions."
            )

        return (
            f"Only {event_count} tab-switch event(s) occurred over "
            f"{duration:.1f} seconds; the activity did not meet the "
            "configured suspicious threshold."
        )

    if event_type == "multiple_faces":
        if prediction == "suspicious":
            return (
                f"Multiple faces were detected for {duration:.1f} seconds, "
                "exceeding the persistence threshold."
            )

        return (
            f"Multiple-face detection lasted only {duration:.1f} seconds "
            "and was treated as a brief event."
        )

    if event_type == "audio_anomaly":
        if prediction == "suspicious":
            return (
                f"Audio anomaly persisted for {duration:.1f} seconds "
                f"with {event_count} event(s), indicating sustained "
                "audio activity."
            )

        return (
            f"Audio anomaly lasted only {duration:.1f} seconds "
            "and did not meet the persistence threshold."
        )

    if event_type == "speech_detected":
        if prediction == "suspicious":
            return (
                f"Speech activity lasted {duration:.1f} seconds "
                f"across {event_count} detections, exceeding the "
                "configured persistence conditions."
            )

        return (
            "Speech activity did not meet the configured duration "
            "and repetition thresholds."
        )

    if event_type == "microphone_noise":
        return (
            "The event is classified as normal background microphone "
            "noise and is not treated as suspicious by the hardened rules."
        )

    if event_type == "camera_freeze":
        return (
            "The camera interruption was treated as a temporary "
            "technical/network event rather than suspicious behaviour."
        )

    return (
        f"The event '{event_type}' did not meet any configured "
        "suspicious-behaviour conditions."
    )