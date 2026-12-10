"""Fit the selected A4 model and write the Assignment 5 hand-off.

Run from the repository root with:
    python -m Project.src.finalize_model
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap
import sklearn

from .build_dataset import join_eligible_sales, read_pluto, read_sales_workbook
from .features import FEATURE_COLUMNS, build_features
from .run_experiment import NUMERIC_FEATURES, _build_pipeline, load_config, load_development_rows


MODEL_SETTINGS = {
    "n_estimators": 200,
    "max_depth": 20,
    "max_features": "sqrt",
    "min_samples_leaf": 2,
    "min_samples_split": 2,
    "random_state": 42,
    "n_jobs": 1,
}
SAMPLE_SIZE = 300
SAMPLE_RANDOM_STATE = 42
RAW_PLUTO_FEATURES = (
    "zipcode",
    "lotarea",
    "bldgarea",
    "numfloors",
    "unitsres",
    "yearbuilt",
)


def _json_value(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def _matches_features(expected: dict[str, Any], actual: dict[str, Any]) -> bool:
    for feature in FEATURE_COLUMNS:
        expected_value = expected[feature]
        actual_value = actual[feature]
        if expected_value is None or pd.isna(expected_value):
            if actual_value is not None and not pd.isna(actual_value):
                return False
        elif actual_value is None or pd.isna(actual_value):
            return False
        elif feature == "zipcode":
            if str(expected_value) != str(actual_value):
                return False
        elif float(expected_value) != float(actual_value):
            return False
    return True


def _parity_example(
    repository_root: Path,
    frame: pd.DataFrame,
    pipeline: Any,
) -> dict[str, Any]:
    raw_dir = repository_root / "Project" / "data" / "raw"
    sales = read_sales_workbook(raw_dir / "2025_queens.xlsx")
    dev_dates = sales["sale_date"].dt.year.eq(2025) & sales["sale_date"].dt.month.le(6)
    sales = sales.loc[dev_dates].copy()
    pluto_path = raw_dir / "pluto_24v2" / "pluto_24v2.csv"
    pluto = read_pluto(pluto_path)
    joined = join_eligible_sales(sales, pluto)

    for _, training_row in frame.iterrows():
        sale_date = training_row["sale_date"]
        expected = {feature: training_row[feature] for feature in FEATURE_COLUMNS}
        candidates = joined.loc[joined["sale_date"].eq(sale_date)]
        for _, sale in candidates.iterrows():
            features = build_features(sale, sale_date)
            if not _matches_features(expected, features):
                continue
            features_frame = pd.DataFrame([features], columns=FEATURE_COLUMNS)
            for feature in NUMERIC_FEATURES:
                features_frame[feature] = pd.to_numeric(
                    features_frame[feature], errors="coerce"
                )
            probability = float(pipeline.predict_proba(features_frame)[0, 1])
            return {
                "sale_date": sale_date.date().isoformat(),
                "raw_pluto_inputs": {
                    field: _json_value(sale[field]) for field in RAW_PLUTO_FEATURES
                },
                "features": {key: _json_value(value) for key, value in features.items()},
                "model_probability": probability,
            }
    raise ValueError("Could not match a January-June training row to raw PLUTO inputs")


def _transformed_feature_groups(names: list[str]) -> list[str]:
    groups = []
    for name in names:
        if name.startswith("zipcode__"):
            groups.append("zipcode")
            continue
        matched = next(
            (feature for feature in NUMERIC_FEATURES if name.endswith(f"__{feature}")),
            None,
        )
        if matched is None:
            raise ValueError(f"Unrecognized transformed feature name: {name}")
        groups.append(matched)
    return groups


def _shap_summary(pipeline: Any, frame: pd.DataFrame) -> list[dict[str, Any]]:
    sample_count = min(SAMPLE_SIZE, len(frame))
    sample = frame.sample(n=sample_count, random_state=SAMPLE_RANDOM_STATE)
    preprocessor = pipeline.named_steps["preprocess"]
    transformed = preprocessor.transform(sample[list(FEATURE_COLUMNS)])
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    transformed = np.asarray(transformed)
    transformed_names = list(preprocessor.get_feature_names_out())
    groups = _transformed_feature_groups(transformed_names)
    if transformed.shape[1] != len(groups):
        raise ValueError("Transformed feature names do not match the SHAP input matrix")

    tree_explainer = shap.TreeExplainer(pipeline.named_steps["model"])
    values = tree_explainer.shap_values(transformed)
    if isinstance(values, list):
        values = values[1]
    values = np.asarray(values)
    if values.ndim == 3:
        if values.shape[-1] != 2:
            raise ValueError(f"Unexpected SHAP output shape: {values.shape}")
        values = values[:, :, 1]
    if values.shape != transformed.shape:
        raise ValueError(
            f"SHAP values shape {values.shape} does not match input {transformed.shape}"
        )

    grouped = {feature: np.zeros(sample_count, dtype=float) for feature in FEATURE_COLUMNS}
    for column, feature in enumerate(groups):
        grouped[feature] += values[:, column]
    ranked = sorted(
        (
            {
                "feature": feature,
                "mean_absolute_shap": float(np.mean(np.abs(grouped[feature]))),
            }
            for feature in FEATURE_COLUMNS
        ),
        key=lambda item: item["mean_absolute_shap"],
        reverse=True,
    )
    return ranked


def finalize_model() -> tuple[Path, Path, Path, Path]:
    repository_root = Path(__file__).resolve().parents[2]
    config_path = repository_root / "Project" / "experiments" / "random_forest_randomized_search.json"
    config = load_config(config_path)
    config["model"]["params"] = dict(MODEL_SETTINGS)
    config["model"].pop("search", None)

    data_path = (config_path.parent / config["data_path"]).resolve()
    frame = load_development_rows(data_path, config)
    X = frame[list(FEATURE_COLUMNS)]
    y = frame[config["target_column"]]
    pipeline = _build_pipeline(config)
    pipeline.fit(X, y)

    artifacts_dir = repository_root / "Project" / "artifacts"
    reports_dir = repository_root / "Project" / "reports"
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    model_path = artifacts_dir / "selected_random_forest.joblib"
    metadata_path = artifacts_dir / "selected_random_forest.metadata.json"
    parity_path = artifacts_dir / "selected_random_forest.parity.json"
    report_path = reports_dir / "selected_random_forest_shap_summary.md"

    joblib.dump(pipeline, model_path)
    metadata = {
        "version": "a4-selected-rf-v1",
        "model_type": "RandomForestClassifier",
        "training_date_range": {
            "start": frame["sale_date"].min().date().isoformat(),
            "end": frame["sale_date"].max().date().isoformat(),
        },
        "training_rows": int(len(frame)),
        "pluto_version": "24v2",
        "features": list(FEATURE_COLUMNS),
        "decision_threshold": None,
        "model_settings": MODEL_SETTINGS,
        "preprocessing": "The fitted sklearn pipeline includes ZIP one-hot encoding and median imputation.",
        "scikit_learn_version": sklearn.__version__,
    }
    with metadata_path.open("w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2, allow_nan=False)
        handle.write("\n")

    parity = _parity_example(repository_root, frame, pipeline)
    with parity_path.open("w", encoding="utf-8") as handle:
        json.dump(parity, handle, indent=2, allow_nan=False)
        handle.write("\n")

    contributions = _shap_summary(pipeline, frame)
    report_lines = [
        "# Selected Random Forest — SHAP summary",
        "",
        "- Model: final pipeline fitted on all 3,750 January–June 2025 development rows.",
        f"- Explanation: SHAP TreeExplainer on the fitted forest, using a reproducible sample of {min(SAMPLE_SIZE, len(frame))} development rows (random seed {SAMPLE_RANDOM_STATE}).",
        "- ZIP one-hot contributions are summed by original feature before calculating mean absolute contribution.",
        "- Values are in the classifier's class-1 output units; this is descriptive, not a holdout evaluation.",
        "",
        "| Rank | Feature | Mean absolute SHAP contribution |",
        "|---:|---|---:|",
    ]
    for rank, item in enumerate(contributions, start=1):
        report_lines.append(
            f"| {rank} | `{item['feature']}` | {item['mean_absolute_shap']:.6f} |"
        )
    report_lines.extend(
        [
            "",
            f"SHAP version: {shap.__version__}. The six feature groups follow the A4 feature module; no July–December rows were used for fitting or explanation.",
            "",
        ]
    )
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    return model_path, metadata_path, parity_path, report_path


def main() -> None:
    for path in finalize_model():
        print(path)


if __name__ == "__main__":
    main()
