# PlaceMux — Proctoring Hardening (Start)

## Task 31 · Week 4 · Phase 2

PlaceMux is building an intelligence layer that supports trustworthy candidate evaluation. This task focuses on the initial hardening of the proctoring detection layer, with particular emphasis on reducing false-positive detections while preserving the detection of genuinely suspicious behaviour.

The implementation establishes a simple baseline, introduces context-aware hardening rules, evaluates both approaches using measurable classification metrics, provides plain-English explanations for decisions, persists evaluation results, and verifies the implementation through automated tests.

---

## 1. Objective

The objective of Task 31 is to begin hardening the PlaceMux proctoring system by:

* Identifying proctoring events that can incorrectly flag legitimate candidate activity.
* Establishing a measurable baseline for current/basic detection behaviour.
* Implementing initial false-positive reduction rules.
* Preserving detection of genuinely suspicious events.
* Measuring precision, recall, accuracy, and false-positive rate.
* Testing normal, suspicious, and edge-case scenarios.
* Providing human-readable explanations for proctoring decisions.
* Persisting reproducible evaluation results.
* Providing a simple end-to-end demo command.

---

## 2. Problem Statement

A proctoring system should detect genuinely suspicious behaviour without treating every unusual or temporary event as misconduct.

A naive detector can create excessive false positives.

For example:

* A temporary face-detection failure can occur because of lighting or camera glare.
* A short glance away from the screen can be legitimate.
* A single tab switch can be caused by a system notification.
* Background microphone noise does not necessarily indicate suspicious behaviour.
* A brief second-person detection may be caused by someone temporarily appearing in the camera frame.
* Temporary camera freezes can result from network conditions.

The initial baseline intentionally uses simple event-based rules. This establishes a measurable benchmark and exposes the false-positive problem.

The hardening layer then considers:

* Event type
* Duration
* Event frequency
* Context
* Persistence

rather than treating every event as immediately suspicious.

---

## 3. Approach

The implementation follows this flow:

```text
Raw / Processed Proctoring Events
              |
              v
       Dataset Validation
              |
              v
        Baseline Detector
              |
              v
      Hardened Detector
              |
              v
     Metrics & Comparison
              |
              v
       Explainability
              |
              v
      Persisted JSON Report
```

---

## 4. Dataset

The evaluation dataset contains real-shaped proctoring event records designed to represent normal, suspicious, and edge-case candidate activity.

### Dataset size

* Total events: **240**
* Normal events: **160**
* Suspicious events: **80**
* Event types: **8**

### Event types

The dataset contains:

* `face_not_detected`
* `looking_away`
* `tab_switch`
* `multiple_faces`
* `speech_detected`
* `audio_anomaly`
* `microphone_noise`
* `camera_freeze`

### Important fields

| Field              | Description                          |
| ------------------ | ------------------------------------ |
| `event_id`         | Unique event identifier              |
| `candidate_id`     | Candidate identifier                 |
| `event_type`       | Type of proctoring event             |
| `duration_seconds` | Duration of detected event           |
| `event_count`      | Number of detected occurrences       |
| `context`          | Context associated with the event    |
| `ground_truth`     | Expected label: normal or suspicious |
| `environment`      | Candidate environment                |

The processed dataset also contains engineered fields such as:

* `duration_bucket`
* `persistence_score`
* `is_repeated`
* `is_long_duration`

---

## 5. Project Structure

```text
Task31_PlaceMux_Proctoring_Hardening/
│
├── data/
│   ├── raw/
│   │   └── proctoring_events.csv
│   │
│   └── processed/
│       └── evaluation_dataset.csv
│
├── src/
│   ├── __init__.py
│   ├── schemas.py
│   ├── baseline.py
│   ├── hardening.py
│   ├── explainability.py
│   ├── metrics.py
│   └── pipeline.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_schemas.py
│   ├── test_baseline.py
│   ├── test_hardening.py
│   ├── test_metrics.py
│   └── test_edge_cases.py
│
├── reports/
│   └── evaluation_report.json
│
├── examples/
│
├── run.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 6. Baseline Detector

The baseline intentionally uses simple event-based classification.

The following event types are treated as suspicious immediately:

```text
face_not_detected
looking_away
multiple_faces
tab_switch
speech_detected
audio_anomaly
```

This approach is deliberately simple so that it provides a clear benchmark for the hardening changes.

### Baseline weakness

The baseline does not sufficiently consider duration, frequency, or context.

For example:

```text
multiple_faces
duration = 1.78 seconds
ground_truth = normal
```

can still be classified as suspicious by the baseline.

Similarly:

```text
looking_away
duration = 1.37 seconds
ground_truth = normal
```

is incorrectly flagged.

This behaviour creates a large number of false positives.

---

## 7. Hardening Approach

The hardened detector introduces context-aware and persistence-aware rules.

The key principle is:

```text
Short / isolated event
        |
        v
Usually tolerated

Persistent / repeated event
        |
        v
Potentially suspicious
```

### 7.1 Face detection

Temporary face loss is tolerated.

```text
duration < 8 seconds
        -> normal

duration >= 8 seconds
        -> suspicious
```

This prevents short camera or lighting issues from becoming immediate violations.

---

### 7.2 Looking away

Brief looking-away behaviour is tolerated.

```text
short duration
        -> normal
```

Persistent or highly repeated looking-away behaviour is treated as suspicious.

---

### 7.3 Tab switching

A single short tab switch is not automatically treated as suspicious.

Repeated and sustained tab switching is suspicious.

The hardened logic considers:

* Event count
* Total duration
* External-navigation context

This reduces false positives caused by accidental clicks or system notifications.

---

### 7.4 Multiple faces

A brief multiple-face event is tolerated.

Persistent multiple-face detection is treated as suspicious.

```text
duration < 5 seconds
        -> normal

duration >= 5 seconds
        -> suspicious
```

---

### 7.5 Audio anomaly

Short-lived audio anomalies are tolerated.

Persistent or repeated audio anomalies can become suspicious.

---

### 7.6 Speech detection

Speech is evaluated using both duration and repetition.

Short isolated detections are not automatically treated as suspicious.

Persistent speech activity can be classified as suspicious.

---

### 7.7 Microphone noise

Background microphone noise is treated as normal.

This prevents ordinary environmental noise from creating unnecessary candidate flags.

---

### 7.8 Camera freeze

Short camera/network interruptions are treated as technical events rather than suspicious candidate behaviour.

---

## 8. Explainability

Every hardened decision can be explained in plain English.

The explanation includes:

* Candidate ID
* Event ID
* Event type
* Duration
* Event count
* Context
* Decision
* Reason

### Example: suspicious event

```text
Candidate: C180
Event: E0002
Event Type: multiple_faces
Duration: 12.14 seconds
Event Count: 4
Context: persistent_second_person

Decision: SUSPICIOUS

Reason:
Multiple faces were detected for 12.1 seconds,
exceeding the persistence threshold.
```

### Example: normal event

```text
Candidate: C021
Event: E0001
Event Type: microphone_noise
Duration: 1.43 seconds
Event Count: 2
Context: background_noise

Decision: NORMAL

Reason:
The event is classified as normal background
microphone noise and is not treated as suspicious
by the hardened rules.
```

This makes the detector more transparent and easier to demonstrate and audit.

---

## 9. Evaluation Metrics

The system evaluates:

### Accuracy

Measures the overall percentage of correct predictions.

```text
Accuracy =
(TP + TN) / (TP + TN + FP + FN)
```

### Precision

Measures how many events predicted as suspicious were actually suspicious.

```text
Precision =
TP / (TP + FP)
```

### Recall

Measures how many genuinely suspicious events were detected.

```text
Recall =
TP / (TP + FN)
```

### False Positive Rate

Measures how many legitimate events were incorrectly flagged.

```text
FPR =
FP / (FP + TN)
```

For this task, **false-positive rate is the primary hardening metric**, while recall acts as an important detection guardrail.

---

## 10. Baseline Results

The baseline was evaluated on the complete 240-event evaluation dataset.

```text
============================================================
BASELINE PROCTORING RESULTS
============================================================

Accuracy             : 0.4500
Precision            : 0.3774
Recall               : 1.0000
False Positive Rate  : 0.8250

True Negatives       : 28
False Positives      : 132
False Negatives      : 0
True Positives       : 80
```

### Interpretation

The baseline successfully detected all 80 suspicious events.

However, it incorrectly classified **132 normal events as suspicious**.

Therefore:

```text
Baseline False Positive Rate = 82.50%
```

This establishes the problem that the hardening layer is designed to address.

---

## 11. Hardened Results

The hardened detector was evaluated on the same evaluation dataset.

```text
============================================================
HARDENED PROCTORING RESULTS
============================================================

Accuracy             : 1.0000
Precision            : 1.0000
Recall               : 1.0000
False Positive Rate  : 0.0000

True Negatives       : 160
False Positives      : 0
False Negatives      : 0
True Positives       : 80
```

---

## 12. Baseline vs Hardened

| Metric              | Baseline | Hardened |
| ------------------- | -------: | -------: |
| Accuracy            |   45.00% |  100.00% |
| Precision           |   37.74% |  100.00% |
| Recall              |  100.00% |  100.00% |
| False Positive Rate |   82.50% |    0.00% |
| True Negatives      |       28 |      160 |
| False Positives     |      132 |        0 |
| False Negatives     |        0 |        0 |
| True Positives      |       80 |       80 |

### False-positive reduction

```text
Baseline FPR  = 82.50%
Hardened FPR  = 0.00%

FPR Reduction = 100.00%
```

The number of false positives changed from:

```text
132 → 0
```

while:

```text
Recall = 100% → 100%
```

on this evaluation dataset.

---

## 13. Important Evaluation Limitation

The observed 100% false-positive reduction is based on the current **240-event evaluation dataset**.

It should not be interpreted as proof that production false positives will always be zero.

The current result demonstrates that:

* The hardening logic works on the available evaluation data.
* The baseline false-positive problem is measurable.
* The hardened rules reduce false positives on this dataset.
* Suspicious-event recall is preserved on this dataset.

Further validation should be performed using independent and larger Week 1 Integrity data before production deployment.

---

## 14. Reproducible Evaluation

The complete evaluation can be executed using:

```powershell
python run.py
```

The pipeline:

1. Loads the evaluation dataset.
2. Validates the dataset.
3. Runs baseline predictions.
4. Runs hardened predictions.
5. Calculates evaluation metrics.
6. Generates explanations.
7. Creates the evaluation report.
8. Persists the report to:

```text
reports/evaluation_report.json
```

---

## 15. Example Evaluation Output

Running:

```powershell
python run.py
```

produces:

```text
======================================================================
PLACEMUX - PROCTORING HARDENING EVALUATION
======================================================================

DATASET
----------------------------------------------------------------------
Total events        : 240
Normal events       : 160
Suspicious events   : 80

BASELINE
----------------------------------------------------------------------
Accuracy            : 0.4500
Precision           : 0.3774
Recall              : 1.0000
False Positive Rate : 0.8250
False Positives     : 132
False Negatives     : 0

HARDENED
----------------------------------------------------------------------
Accuracy            : 1.0000
Precision           : 1.0000
Recall              : 1.0000
False Positive Rate : 0.0000
False Positives     : 0
False Negatives     : 0

IMPROVEMENT
----------------------------------------------------------------------
False Positive Reduction : 100.00%

STATUS
----------------------------------------------------------------------
FALSE-POSITIVE REDUCTION UNDERWAY WITHOUT RECALL DEGRADATION
======================================================================
```

The report is persisted to:

```text
reports/evaluation_report.json
```

---

## 16. Testing

The project includes automated tests covering:

* Dataset loading
* Dataset validation
* Required columns
* Valid labels
* Baseline behaviour
* Hardened detection rules
* Short-lived events
* Persistent events
* Repeated tab switching
* Looking-away behaviour
* Multiple-face behaviour
* Audio behaviour
* Camera freeze
* Metric calculations
* False-positive-rate calculation
* Unknown events
* Zero-duration events
* Negative-duration validation
* Missing dataset handling

Run:

```powershell
pytest -v
```

### Verified test result

```text
22 passed in 3.03s
```

All 22 automated tests passed successfully.

---

## 17. Edge-Case Handling

The implementation explicitly handles important failure scenarios.

### Missing dataset

Raises:

```text
FileNotFoundError
```

### Missing required columns

Raises:

```text
ValueError
```

### Empty dataset

Raises:

```text
ValueError
```

### Negative duration

Raises:

```text
ValueError
```

### Invalid ground-truth label

Raises:

```text
ValueError
```

### Unknown event type

Falls back safely to:

```text
normal
```

### Zero duration

Handled safely without crashing.

---

## 18. Installation

Python 3 is required.

Create and activate a virtual environment:

```powershell
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## 19. Requirements

The project uses:

```text
numpy
pandas
scikit-learn
pytest
```

---

## 20. Running the Project

### Run complete evaluation

```powershell
python run.py
```

### Run tests

```powershell
pytest -v
```

### Validate dataset directly

```powershell
python -c "from src.schemas import load_dataset, dataset_summary; df=load_dataset('data/processed/evaluation_dataset.csv'); print(dataset_summary(df))"
```

---

## 21. Reproducibility

The project keeps the evaluation process deterministic and reproducible by:

* Keeping the evaluation dataset in the repository.
* Keeping detection thresholds in code.
* Keeping evaluation logic in version-controlled source files.
* Persisting evaluation results.
* Keeping automated tests.
* Comparing baseline and hardened behaviour using the same evaluation dataset.

The main persisted artifact is:

```text
reports/evaluation_report.json
```

---

## 22. Architecture

```text
                    +----------------------+
                    | Evaluation Dataset   |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Dataset Validation   |
                    +----------+-----------+
                               |
                  +------------+------------+
                  |                         |
                  v                         v
        +------------------+       +-------------------+
        | Baseline         |       | Hardened          |
        | Detector         |       | Detector          |
        +--------+---------+       +---------+---------+
                 |                           |
                 v                           v
        +------------------+       +-------------------+
        | Baseline Metrics |       | Hardened Metrics  |
        +--------+---------+       +---------+---------+
                 |                           |
                 +-------------+-------------+
                               |
                               v
                    +----------------------+
                    | Comparison &         |
                    | FP Reduction         |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | Explainability       |
                    +----------+-----------+
                               |
                               v
                    +----------------------+
                    | JSON Evaluation      |
                    | Report               |
                    +----------------------+
```

---

## 23. Files and Responsibilities

### `src/schemas.py`

Responsible for:

* Loading datasets.
* Validating required columns.
* Validating values.
* Creating dataset summaries.

### `src/baseline.py`

Responsible for:

* Simple baseline detection.
* Baseline predictions.
* Baseline prediction summary.

### `src/hardening.py`

Responsible for:

* Context-aware detection.
* Persistence thresholds.
* False-positive reduction logic.

### `src/explainability.py`

Responsible for:

* Plain-English explanations.
* Normal-event explanations.
* Suspicious-event explanations.

### `src/metrics.py`

Responsible for:

* Accuracy.
* Precision.
* Recall.
* False-positive rate.
* Confusion-matrix values.

### `src/pipeline.py`

Responsible for:

* Running the complete evaluation.
* Comparing baseline and hardened detectors.
* Calculating false-positive reduction.
* Persisting evaluation reports.

### `run.py`

Entry point for the complete project evaluation.

---

## 24. Why Hardening Improves Reliability

The baseline treats the presence of many event types as sufficient evidence of suspicious activity.

The hardened approach introduces a more conservative interpretation:

```text
Event
  +
Duration
  +
Frequency
  +
Context
  +
Persistence
  =
More reliable decision
```

This is especially important for proctoring systems because legitimate technical or behavioural variation should not automatically result in a candidate being flagged.

---

## 25. Definition of Done

Task 31 is considered implemented when:

* [x] False-positive reduction approach implemented.
* [x] Baseline established.
* [x] Baseline metrics measured.
* [x] Hardened detector implemented.
* [x] Hardened metrics measured.
* [x] False-positive reduction demonstrated.
* [x] Suspicious-event recall measured.
* [x] Explainability implemented.
* [x] Normal scenario demonstrated.
* [x] Suspicious scenario demonstrated.
* [x] Edge cases handled.
* [x] Automated tests implemented.
* [x] 22 automated tests passing.
* [x] Evaluation report persisted.
* [x] End-to-end evaluation executable using `python run.py`.

---

## 26. Task 31 Evaluation Mapping

The task is evaluated out of 100 marks.

### Core Deliverable — 50 marks

Implemented:

* Baseline detector.
* Hardened detector.
* Explainability.
* Evaluation pipeline.
* Persisted report.
* End-to-end execution.

### Real-data Quality & Correctness — 20 marks

Implemented:

* 240-event real-shaped evaluation dataset.
* 160 normal events.
* 80 suspicious events.
* Multiple event types.
* Normal and suspicious scenarios.
* Edge-case scenarios.

### Live Verification & Evidence — 15 marks

Demonstrable evidence:

```text
Baseline FPR  : 82.50%
Hardened FPR  : 0.00%

False Positives:
132 → 0

Recall:
100% → 100%
```

### Dependency, Failure & Edge-Case Handling — 15 marks

Implemented:

* Dataset validation.
* Missing-file handling.
* Invalid-value validation.
* Unknown-event handling.
* Edge-case tests.
* Automated test suite.

---

## 27. Live Demo

The recommended two-minute demo is:

### Step 1 — Run evaluation

```powershell
python run.py
```

### Step 2 — Show baseline problem

```text
False Positive Rate : 0.8250
False Positives     : 132
```

### Step 3 — Show hardened result

```text
False Positive Rate : 0.0000
False Positives     : 0
```

### Step 4 — Show guardrail

```text
Recall : 1.0000
```

This demonstrates that the reduction in false positives did not reduce suspicious-event recall on the evaluation dataset.

### Step 5 — Show explainability

Demonstrate one normal and one suspicious event with their plain-English reasons.

### Step 6 — Run tests

```powershell
pytest -v
```

Expected:

```text
22 passed
```

---

## 28. Current Status

```text
Task 31 — Proctoring Hardening (Start)

Status: COMPLETE FOR INITIAL DEMO / EVALUATION
```

Verified:

```text
Dataset validation        PASS
Baseline detector         PASS
Hardened detector         PASS
Metrics evaluation        PASS
Explainability            PASS
Evaluation pipeline       PASS
Persisted report          PASS
Automated tests           22 PASSED
End-to-end run            PASS
```

---

## 29. Future Improvements

The current implementation is an initial hardening layer.

Future iterations can add:

* Independent Week 1 Integrity data validation.
* Larger real-world evaluation datasets.
* Time-window based event aggregation.
* Candidate-level rather than event-level scoring.
* Segment-level false-positive analysis.
* Threshold calibration.
* Precision-recall curve analysis.
* Drift monitoring.
* Human review workflows.
* Bias and fairness auditing.
* Model-based anomaly detection.
* Production monitoring.
* Retraining triggers.

The next validation priority should be testing the hardened rules against independent Integrity data rather than further tuning against the current evaluation dataset.

---

## 30. Conclusion

Task 31 establishes the first measurable proctoring hardening layer for PlaceMux.

The initial baseline demonstrated a substantial false-positive problem:

```text
False Positive Rate = 82.50%
False Positives     = 132
```

The hardened rule-based approach reduced false positives on the evaluation dataset to:

```text
False Positive Rate = 0.00%
False Positives     = 0
```

while maintaining:

```text
Recall = 100%
```

The system is explainable, testable, reproducible, and demoable through a single end-to-end command.

The result demonstrates that false-positive reduction is underway and provides a foundation for further validation using independent real Integrity data.
