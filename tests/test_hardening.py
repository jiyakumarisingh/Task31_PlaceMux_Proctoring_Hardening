import pandas as pd

from src.hardening import hardened_predict


def make_row(
    event_type,
    duration_seconds,
    event_count,
    context="test",
):
    return pd.Series(
        {
            "event_type": event_type,
            "duration_seconds": duration_seconds,
            "event_count": event_count,
            "context": context,
        }
    )


def test_short_face_absence_is_normal():
    row = make_row(
        "face_not_detected",
        2.0,
        1,
    )

    assert hardened_predict(row) == "normal"


def test_persistent_face_absence_is_suspicious():
    row = make_row(
        "face_not_detected",
        10.0,
        3,
    )

    assert hardened_predict(row) == "suspicious"


def test_single_tab_switch_is_normal():
    row = make_row(
        "tab_switch",
        1.0,
        1,
    )

    assert hardened_predict(row) == "normal"


def test_repeated_tab_switch_is_suspicious():
    row = make_row(
        "tab_switch",
        18.0,
        5,
        "repeated_external_navigation",
    )

    assert hardened_predict(row) == "suspicious"


def test_brief_looking_away_is_normal():
    row = make_row(
        "looking_away",
        2.0,
        1,
    )

    assert hardened_predict(row) == "normal"


def test_persistent_looking_away_is_suspicious():
    row = make_row(
        "looking_away",
        35.0,
        8,
    )

    assert hardened_predict(row) == "suspicious"


def test_brief_multiple_faces_is_normal():
    row = make_row(
        "multiple_faces",
        1.5,
        1,
    )

    assert hardened_predict(row) == "normal"


def test_persistent_multiple_faces_is_suspicious():
    row = make_row(
        "multiple_faces",
        10.0,
        3,
    )

    assert hardened_predict(row) == "suspicious"


def test_microphone_noise_is_normal():
    row = make_row(
        "microphone_noise",
        2.0,
        2,
        "background_noise",
    )

    assert hardened_predict(row) == "normal"


def test_camera_freeze_is_normal():
    row = make_row(
        "camera_freeze",
        3.0,
        2,
        "network_jitter",
    )

    assert hardened_predict(row) == "normal"