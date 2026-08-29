from pathlib import Path
from typing import Any

import pandas as pd

from src.baseline import add_baseline_predictions
from src.hardening import add_hardened_predictions
from src.metrics import evaluate_predictions
from src.explainability import explain_prediction
from src.schemas import load_dataset


def calculate_fp_reduction(
    baseline_metrics: dict[str, Any],
    hardened_metrics: dict[str, Any],
) -> float:
    """
    Calculate percentage reduction in false-positive rate.
    """

    baseline_fpr = baseline_metrics["false_positive_rate"]
    hardened_fpr = hardened_metrics["false_positive_rate"]

    if baseline_fpr == 0:
        return 0.0

    reduction = (
        (baseline_fpr - hardened_fpr)
        / baseline_fpr
    ) * 100

    return round(float(reduction), 2)


def build_evaluation_report(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Run baseline and hardened proctoring evaluation.
    """

    result = add_baseline_predictions(df)
    result = add_hardened_predictions(result)

    baseline_metrics = evaluate_predictions(
        result,
        "baseline_prediction",
    )

    hardened_metrics = evaluate_predictions(
        result,
        "hardened_prediction",
    )

    fp_reduction = calculate_fp_reduction(
        baseline_metrics,
        hardened_metrics,
    )

    normal_example = result[
        (result["ground_truth"] == "normal")
        & (result["hardened_prediction"] == "normal")
    ]

    suspicious_example = result[
        (result["ground_truth"] == "suspicious")
        & (result["hardened_prediction"] == "suspicious")
    ]

    explanations = {}

    if not normal_example.empty:
        explanations["normal_example"] = explain_prediction(
            normal_example.iloc[0]
        )

    if not suspicious_example.empty:
        explanations["suspicious_example"] = explain_prediction(
            suspicious_example.iloc[0]
        )

    return {
        "dataset": {
            "rows": len(result),
            "normal_events": int(
                (result["ground_truth"] == "normal").sum()
            ),
            "suspicious_events": int(
                (result["ground_truth"] == "suspicious").sum()
            ),
        },
        "baseline": baseline_metrics,
        "hardened": hardened_metrics,
        "false_positive_reduction_percent": fp_reduction,
        "explanations": explanations,
    }


def save_report(
    report: dict[str, Any],
    output_path: str | Path,
) -> None:
    """
    Save evaluation report as JSON.
    """

    import json

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
        )


def run_evaluation(
    dataset_path: str | Path,
    report_path: str | Path,
) -> dict[str, Any]:
    """
    Complete reproducible evaluation pipeline.
    """

    df = load_dataset(dataset_path)

    report = build_evaluation_report(df)

    save_report(
        report,
        report_path,
    )

    return report


def print_evaluation_report(
    report: dict[str, Any],
) -> None:
    """
    Print the evaluation report in a demo-friendly format.
    """

    dataset = report["dataset"]
    baseline = report["baseline"]
    hardened = report["hardened"]

    print("=" * 70)
    print("PLACEMUX - PROCTORING HARDENING EVALUATION")
    print("=" * 70)

    print("\nDATASET")
    print("-" * 70)
    print(f"Total events        : {dataset['rows']}")
    print(f"Normal events       : {dataset['normal_events']}")
    print(f"Suspicious events   : {dataset['suspicious_events']}")

    print("\nBASELINE")
    print("-" * 70)
    print(f"Accuracy            : {baseline['accuracy']:.4f}")
    print(f"Precision           : {baseline['precision']:.4f}")
    print(f"Recall              : {baseline['recall']:.4f}")
    print(
        f"False Positive Rate : "
        f"{baseline['false_positive_rate']:.4f}"
    )
    print(f"False Positives     : {baseline['false_positives']}")
    print(f"False Negatives     : {baseline['false_negatives']}")

    print("\nHARDENED")
    print("-" * 70)
    print(f"Accuracy            : {hardened['accuracy']:.4f}")
    print(f"Precision           : {hardened['precision']:.4f}")
    print(f"Recall              : {hardened['recall']:.4f}")
    print(
        f"False Positive Rate : "
        f"{hardened['false_positive_rate']:.4f}"
    )
    print(f"False Positives     : {hardened['false_positives']}")
    print(f"False Negatives     : {hardened['false_negatives']}")

    print("\nIMPROVEMENT")
    print("-" * 70)
    print(
        "False Positive Reduction : "
        f"{report['false_positive_reduction_percent']:.2f}%"
    )

    print("\nSTATUS")
    print("-" * 70)

    if (
        hardened["false_positive_rate"]
        < baseline["false_positive_rate"]
        and hardened["recall"] >= baseline["recall"]
    ):
        print(
            "FALSE-POSITIVE REDUCTION UNDERWAY "
            "WITHOUT RECALL DEGRADATION"
        )
    else:
        print(
            "FURTHER HARDENING REQUIRED"
        )

    print("=" * 70)