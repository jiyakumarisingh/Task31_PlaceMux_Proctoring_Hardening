from pathlib import Path

from src.pipeline import (
    print_evaluation_report,
    run_evaluation,
)


PROJECT_ROOT = Path(__file__).resolve().parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "evaluation_dataset.csv"
)

REPORT_PATH = (
    PROJECT_ROOT
    / "reports"
    / "evaluation_report.json"
)


def main() -> None:
    """Run the complete proctoring hardening evaluation."""

    report = run_evaluation(
        dataset_path=DATASET_PATH,
        report_path=REPORT_PATH,
    )

    print_evaluation_report(report)

    print()
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()