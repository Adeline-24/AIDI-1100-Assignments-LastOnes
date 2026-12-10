"""Score the selected A4 model on the July-December 2025 holdout exactly once.

Run from the repository root with:
    python -m Project.src.evaluate_holdout
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.metrics import brier_score_loss

from .features import FEATURE_COLUMNS, normalize_zipcode
from .run_experiment import NUMERIC_FEATURES


EXPECTED_HOLDOUT_ROWS = 4_144


def _read_holdout(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    required_columns = {"sale_date", "label", *FEATURE_COLUMNS}
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ValueError(f"Dataset has no CSV header: {path}")
            missing = required_columns.difference(reader.fieldnames)
            if missing:
                raise ValueError(
                    f"Dataset is missing required columns: {', '.join(sorted(missing))}"
                )
            rows = []
            for row in reader:
                date_text = row["sale_date"]
                try:
                    sale_date = datetime.fromisoformat(date_text)
                except ValueError:
                    continue
                if sale_date.year == 2025 and 7 <= sale_date.month <= 12:
                    rows.append(row)
    except FileNotFoundError as error:
        raise ValueError(f"Labeled dataset not found: {path}") from error

    if len(rows) != EXPECTED_HOLDOUT_ROWS:
        raise ValueError(
            f"Expected {EXPECTED_HOLDOUT_ROWS} July-December rows; found {len(rows)}"
        )

    frame = pd.DataFrame(
        [{feature: row[feature] for feature in FEATURE_COLUMNS} for row in rows]
    )
    targets = pd.to_numeric(
        pd.Series([row["label"] for row in rows]), errors="coerce"
    )
    if targets.isna().any() or not targets.isin([0, 1]).all():
        raise ValueError("Holdout labels must be non-missing binary values 0 or 1")
    frame["zipcode"] = frame["zipcode"].map(normalize_zipcode)
    if frame["zipcode"].isna().any():
        raise ValueError("Holdout contains an invalid PLUTO ZIP feature")
    for feature in NUMERIC_FEATURES:
        frame[feature] = pd.to_numeric(frame[feature], errors="coerce")

    return frame[list(FEATURE_COLUMNS)], targets.astype(int)


def evaluate_holdout() -> Path:
    project_dir = Path(__file__).resolve().parents[1]
    model_path = project_dir / "artifacts" / "selected_random_forest.joblib"
    dataset_path = project_dir / "data" / "processed" / "labeled_sales_2025.csv"
    result_path = project_dir / "artifacts" / "final_holdout_evaluation.json"

    if result_path.exists():
        raise FileExistsError(
            f"Final holdout score already exists; refusing to score it again: {result_path}"
        )
    if not model_path.is_file():
        raise ValueError(f"Selected model artifact not found: {model_path}")

    features, targets = _read_holdout(dataset_path)
    pipeline: Any = joblib.load(model_path)
    probabilities = pipeline.predict_proba(features)
    model_classes = list(pipeline.named_steps["model"].classes_)
    if probabilities.ndim != 2 or probabilities.shape[0] != len(targets):
        raise ValueError("Selected model returned an invalid probability matrix")
    try:
        positive_index = model_classes.index(1)
    except ValueError as error:
        raise ValueError("Selected model has no class-1 probability") from error
    positive_probabilities = probabilities[:, positive_index]
    score = float(brier_score_loss(targets, positive_probabilities))

    result = {
        "model_artifact": "selected_random_forest.joblib",
        "model_version": "a4-selected-rf-v1",
        "evaluation_date_utc": datetime.now(timezone.utc).isoformat(),
        "holdout_period": "2025-07-01 through 2025-12-31",
        "rows_scored": int(len(targets)),
        "positive_label_share": float(targets.mean()),
        "primary_metric": "brier_score",
        "brier_score": score,
        "threshold": None,
        "holdout_used_for_tuning_or_selection": False,
    }
    result_path.parent.mkdir(parents=True, exist_ok=True)
    with result_path.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(f"Final holdout Brier score: {score:.6f}")
    print(f"Wrote one-time evaluation result to {result_path}")
    return result_path


def main() -> None:
    evaluate_holdout()


if __name__ == "__main__":
    main()
