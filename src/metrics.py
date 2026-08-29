from typing import Dict, Any

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
)


def calculate_metrics(
    y_true: pd.Series,
    y_pred: pd.Series,
) -> Dict[str, Any]:
    """
    Calculate evaluation metrics for the proctoring detector.

    Positive class:
        suspicious

    Negative class:
        normal
    """

    labels = ["normal", "suspicious"]

    accuracy = accuracy_score(y_true, y_pred)

    precision = precision_score(
        y_true,
        y_pred,
        pos_label="suspicious",
        zero_division=0,
    )

    recall = recall_score(
        y_true,
        y_pred,
        pos_label="suspicious",
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_true,
        y_pred,
        labels=labels,
    )

    tn, fp, fn, tp = matrix.ravel()

    false_positive_rate = (
        fp / (fp + tn)
        if (fp + tn) > 0
        else 0.0
    )

    return {
        "accuracy": round(float(accuracy), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "false_positive_rate": round(
            float(false_positive_rate),
            4,
        ),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_positives": int(tp),
    }


def evaluate_predictions(
    df: pd.DataFrame,
    prediction_column: str,
) -> Dict[str, Any]:
    """
    Evaluate a prediction column against ground truth.
    """

    if "ground_truth" not in df.columns:
        raise ValueError(
            "Dataset must contain 'ground_truth'."
        )

    if prediction_column not in df.columns:
        raise ValueError(
            f"Prediction column not found: {prediction_column}"
        )

    return calculate_metrics(
        df["ground_truth"],
        df[prediction_column],
    )


def print_metrics(
    metrics: Dict[str, Any],
    title: str = "Evaluation Results",
) -> None:
    """Print metrics in a readable format."""

    print("=" * 60)
    print(title)
    print("=" * 60)

    print(
        f"Accuracy             : "
        f"{metrics['accuracy']:.4f}"
    )

    print(
        f"Precision            : "
        f"{metrics['precision']:.4f}"
    )

    print(
        f"Recall               : "
        f"{metrics['recall']:.4f}"
    )

    print(
        f"False Positive Rate  : "
        f"{metrics['false_positive_rate']:.4f}"
    )

    print("-" * 60)

    print(
        f"True Negatives       : "
        f"{metrics['true_negatives']}"
    )

    print(
        f"False Positives      : "
        f"{metrics['false_positives']}"
    )

    print(
        f"False Negatives      : "
        f"{metrics['false_negatives']}"
    )

    print(
        f"True Positives       : "
        f"{metrics['true_positives']}"
    )

    print("=" * 60)