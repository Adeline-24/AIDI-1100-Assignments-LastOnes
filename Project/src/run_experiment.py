"""Run one config-driven January-June experiment.

Run from the repository root with:
    python -m Project.src.run_experiment Project/experiments/baseline_lr.json
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .features import FEATURE_COLUMNS, normalize_zipcode


EXCLUDED_COLUMNS = frozenset({"sale_price", "comparison_count", "comparison_median"})
NUMERIC_FEATURES = tuple(
    column for column in FEATURE_COLUMNS if column != "zipcode"
)
REQUIRED_CONFIG_KEYS = {
    "experiment_id",
    "data_path",
    "target_column",
    "date_column",
    "development_year",
    "development_months",
    "folds",
    "features",
    "model",
    "random_state",
    "comparison",
    "selected_model_explanation_method",
}


def _validate_folds(folds: Any, development_months: Sequence[int]) -> None:
    if not isinstance(folds, list) or not folds:
        raise ValueError("Config 'folds' must be a non-empty list")
    expected_validation_months = list(development_months)[3:]
    seen_validation_months = []
    for fold in folds:
        if not isinstance(fold, dict) or set(fold) != {
            "train_months",
            "validation_month",
        }:
            raise ValueError(
                "Each fold must contain only train_months and validation_month"
            )
        train_months = fold["train_months"]
        validation_month = fold["validation_month"]
        if (
            not isinstance(train_months, list)
            or not train_months
            or any(type(month) is not int for month in train_months)
        ):
            raise ValueError("Each fold needs integer train_months")
        if type(validation_month) is not int:
            raise ValueError("Each fold needs an integer validation_month")
        if train_months != sorted(set(train_months)):
            raise ValueError("Fold train_months must be unique and increasing")
        if validation_month not in development_months:
            raise ValueError("Validation month must be in development_months")
        expected_train_months = [
            month for month in development_months if month < validation_month
        ]
        if train_months != expected_train_months:
            raise ValueError(
                "Folds must expand from all earlier development months only"
            )
        seen_validation_months.append(validation_month)
    if seen_validation_months != expected_validation_months:
        raise ValueError(
            "Folds must validate the final three development months in order"
        )


def validate_config(config: Any) -> dict[str, Any]:
    """Validate a parsed experiment config and return it unchanged."""
    if not isinstance(config, dict):
        raise ValueError("Experiment config must be a JSON object")
    missing = REQUIRED_CONFIG_KEYS.difference(config)
    if missing:
        raise ValueError(f"Config is missing required keys: {', '.join(sorted(missing))}")
    if not isinstance(config["experiment_id"], str) or not config["experiment_id"]:
        raise ValueError("Config 'experiment_id' must be a non-empty string")
    if not isinstance(config["data_path"], str) or not config["data_path"]:
        raise ValueError("Config 'data_path' must be a non-empty string")
    if config["target_column"] != "label":
        raise ValueError("Only the approved 'label' target is supported")
    if config["date_column"] != "sale_date":
        raise ValueError("Only the approved 'sale_date' column is supported")
    if type(config["development_year"]) is not int or config["development_year"] != 2025:
        raise ValueError("Development data must be calendar year 2025")
    months = config["development_months"]
    if months != [1, 2, 3, 4, 5, 6]:
        raise ValueError("development_months must be January through June [1, 2, 3, 4, 5, 6]")
    _validate_folds(config["folds"], months)

    features = config["features"]
    if not isinstance(features, list) or not features:
        raise ValueError("Config 'features' must be a non-empty list")
    if len(features) != len(set(features)):
        raise ValueError("Config 'features' cannot contain duplicates")
    if EXCLUDED_COLUMNS.intersection(features):
        excluded = ", ".join(sorted(EXCLUDED_COLUMNS.intersection(features)))
        raise ValueError(f"Forbidden target-time/leakage columns in features: {excluded}")
    invalid_features = set(features).difference(FEATURE_COLUMNS)
    if invalid_features:
        raise ValueError(f"Unsupported feature columns: {', '.join(sorted(invalid_features))}")

    model = config["model"]
    if not isinstance(model, dict) or set(model).difference({"type", "params", "search"}):
        raise ValueError("Config 'model' must contain type, params, and optional search")
    if model.get("type") not in {
        "dummy_prior",
        "logistic_regression",
        "random_forest",
    }:
        raise ValueError("Unsupported model type")
    params = model.get("params", {})
    if not isinstance(params, dict):
        raise ValueError("Model params must be a JSON object")
    parameter_keys = {
        "dummy_prior": set(),
        "logistic_regression": {"alpha", "max_iter", "solver", "class_weight"},
        "random_forest": {
            "n_estimators",
            "max_depth",
            "min_samples_split",
            "min_samples_leaf",
            "max_features",
            "class_weight",
            "n_jobs",
            "random_state",
        },
    }[model["type"]]
    invalid_params = set(params).difference(parameter_keys)
    if invalid_params:
        raise ValueError(f"Unsupported model params: {', '.join(sorted(invalid_params))}")

    search = model.get("search")
    if search is not None:
        if model["type"] != "random_forest":
            raise ValueError("Nested search is supported only for Random Forest")
        if not isinstance(search, dict) or set(search) != {
            "n_iter",
            "parameter_distributions",
        }:
            raise ValueError("Search needs n_iter and parameter_distributions")
        if search["n_iter"] != 12:
            raise ValueError("RandomizedSearchCV must use exactly 12 draws")
        distributions = search["parameter_distributions"]
        allowed_search_params = {
            "n_estimators",
            "max_depth",
            "min_samples_split",
            "min_samples_leaf",
            "max_features",
        }
        if (
            not isinstance(distributions, dict)
            or not distributions
            or set(distributions).difference(allowed_search_params)
            or any(not isinstance(values, list) or not values for values in distributions.values())
        ):
            raise ValueError("Search parameter_distributions must contain non-empty lists")
    elif "search" in model:
        raise ValueError("Model search must be an object")

    if type(config["random_state"]) is not int:
        raise ValueError("Config 'random_state' must be an integer")
    if config["selected_model_explanation_method"] != "SHAP":
        raise ValueError("The approved selected-model explanation method is SHAP")
    comparison = config["comparison"]
    if (
        not isinstance(comparison, dict)
        or set(comparison) != {"question", "expected_direction"}
        or not all(isinstance(comparison[key], str) and comparison[key].strip()
                   for key in ("question", "expected_direction"))
    ):
        raise ValueError(
            "Config comparison needs non-empty question and expected_direction strings"
        )
    return config


def load_config(path: Path) -> dict[str, Any]:
    """Load and validate one JSON experiment config."""
    try:
        with path.open(encoding="utf-8") as handle:
            config = json.load(handle)
    except FileNotFoundError as error:
        raise ValueError(f"Experiment config not found: {path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in experiment config {path}: {error}") from error
    return validate_config(config)


def load_development_rows(path: Path, config: dict[str, Any]) -> pd.DataFrame:
    """Read only January-June 2025 row values for modeling; skip all other dates."""
    required_columns = {
        config["date_column"],
        config["target_column"],
        *config["features"],
    }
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
                date_text = row[config["date_column"]]
                if not date_text or len(date_text) < 7:
                    continue
                if date_text[:4] != str(config["development_year"]):
                    continue
                try:
                    month = int(date_text[5:7])
                except ValueError:
                    continue
                if month not in config["development_months"]:
                    continue
                rows.append({column: row[column] for column in required_columns})
    except FileNotFoundError as error:
        raise ValueError(f"Labeled dataset not found: {path}") from error

    if not rows:
        raise ValueError("No labeled January-June 2025 rows found in the dataset")
    frame = pd.DataFrame(rows)
    try:
        frame[config["date_column"]] = pd.to_datetime(
            frame[config["date_column"]], format="%Y-%m-%d", errors="raise"
        )
    except (TypeError, ValueError) as error:
        raise ValueError("Development rows contain an invalid sale_date") from error
    development_month_mask = frame[config["date_column"]].dt.month.isin(
        config["development_months"]
    )
    if (
        frame[config["date_column"]].dt.year.ne(config["development_year"]).any()
        or not development_month_mask.all()
    ):
        raise ValueError("Only January-June 2025 rows may enter the experiment")

    labels = pd.to_numeric(frame[config["target_column"]], errors="coerce")
    if labels.isna().any() or not labels.isin([0, 1]).all():
        raise ValueError("Development labels must be non-missing binary values 0 or 1")
    frame[config["target_column"]] = labels.astype(int)
    if "zipcode" in config["features"]:
        frame["zipcode"] = frame["zipcode"].map(normalize_zipcode).fillna("__MISSING__")
    for feature in set(config["features"]).intersection(NUMERIC_FEATURES):
        frame[feature] = pd.to_numeric(frame[feature], errors="coerce")

    month_counts = frame[config["date_column"]].dt.month.value_counts()
    missing_months = [
        month for month in config["development_months"] if month_counts.get(month, 0) == 0
    ]
    if missing_months:
        names = ", ".join(f"2025-{month:02d}" for month in missing_months)
        raise ValueError(f"Development dataset has no labeled rows for: {names}")
    return frame.reset_index(drop=True)


def build_temporal_fold_indices(
    months: Sequence[int], fold_specs: Sequence[dict[str, Any]]
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return expanding train/validation row indices for configured calendar folds."""
    month_values = np.asarray(months)
    indices = []
    for fold in fold_specs:
        train_months = fold["train_months"]
        validation_month = fold["validation_month"]
        train_indices = np.flatnonzero(np.isin(month_values, train_months))
        validation_indices = np.flatnonzero(month_values == validation_month)
        if not len(train_indices) or not len(validation_indices):
            raise ValueError(
                f"Fold for month {validation_month} has an empty train or validation window"
            )
        if month_values[train_indices].max() >= validation_month:
            raise ValueError("Temporal leakage: training rows must precede validation")
        indices.append((train_indices, validation_indices))
    return indices


def _inner_expanding_folds(months: Sequence[int]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Use each month after the first as validation, with only earlier months training."""
    ordered_months = sorted(set(int(month) for month in months))
    inner_specs = [
        {
            "train_months": ordered_months[:position],
            "validation_month": ordered_months[position],
        }
        for position in range(1, len(ordered_months))
    ]
    if not inner_specs:
        raise ValueError("Nested tuning needs at least two earlier training months")
    return build_temporal_fold_indices(months, inner_specs)


def _build_pipeline(config: dict[str, Any]) -> Pipeline:
    features = config["features"]
    numeric_features = [feature for feature in features if feature in NUMERIC_FEATURES]
    transformers = []
    if "zipcode" in features:
        transformers.append(
            ("zipcode", OneHotEncoder(handle_unknown="ignore"), ["zipcode"])
        )
    if numeric_features:
        numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
        if config["model"]["type"] == "logistic_regression":
            numeric_steps.append(("scaler", StandardScaler()))
        transformers.append(
            ("numeric", Pipeline(numeric_steps), numeric_features)
        )
    preprocessor = ColumnTransformer(transformers, remainder="drop")

    model_type = config["model"]["type"]
    params = dict(config["model"].get("params", {}))
    if model_type == "dummy_prior":
        classifier = DummyClassifier(strategy="prior")
    elif model_type == "logistic_regression":
        classifier = LogisticRegression(**params)
    else:
        params.setdefault("random_state", config["random_state"])
        params.setdefault("n_jobs", 1)
        classifier = RandomForestClassifier(**params)
    return Pipeline([("preprocess", preprocessor), ("model", classifier)])


def _run_nested_search(
    pipeline: Pipeline,
    config: dict[str, Any],
    X_train: pd.DataFrame,
    y_train: pd.Series,
    training_months: Sequence[int],
) -> tuple[Pipeline, dict[str, Any]]:
    search_config = config["model"]["search"]
    parameter_distributions = {
        f"model__{name}": values
        for name, values in search_config["parameter_distributions"].items()
    }
    search = RandomizedSearchCV(
        estimator=pipeline,
        param_distributions=parameter_distributions,
        n_iter=search_config["n_iter"],
        scoring="neg_brier_score",
        cv=_inner_expanding_folds(training_months),
        refit=True,
        random_state=config["random_state"],
        n_jobs=1,
        error_score="raise",
    )
    search.fit(X_train, y_train)
    return search.best_estimator_, search.best_params_


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def run_experiment(config_path: Path) -> Path:
    """Run one experiment and write its result beside the config."""
    config_path = config_path.resolve()
    config = load_config(config_path)
    data_path = (config_path.parent / config["data_path"]).resolve()
    frame = load_development_rows(data_path, config)
    month_values = frame[config["date_column"]].dt.month.to_numpy()
    folds = build_temporal_fold_indices(month_values, config["folds"])
    predictions: list[float] = []
    observed: list[int] = []
    per_fold = []
    tuned_best_params = []

    for fold_spec, (train_indices, validation_indices) in zip(config["folds"], folds):
        X_train = frame.iloc[train_indices][config["features"]]
        y_train = frame.iloc[train_indices][config["target_column"]]
        X_validation = frame.iloc[validation_indices][config["features"]]
        y_validation = frame.iloc[validation_indices][config["target_column"]]
        pipeline = _build_pipeline(config)
        best_params = None
        if "search" in config["model"]:
            pipeline, best_params = _run_nested_search(
                pipeline,
                config,
                X_train,
                y_train,
                month_values[train_indices],
            )
            tuned_best_params.append(
                {
                    "validation_month": f"{config['development_year']}-{fold_spec['validation_month']:02d}",
                    "params": _json_safe(best_params),
                }
            )
        else:
            pipeline.fit(X_train, y_train)
        probabilities = pipeline.predict_proba(X_validation)[:, 1]
        score = brier_score_loss(y_validation, probabilities)
        predictions.extend(float(value) for value in probabilities)
        observed.extend(int(value) for value in y_validation)
        per_fold.append(
            {
                "train_months": [
                    f"{config['development_year']}-{month:02d}"
                    for month in fold_spec["train_months"]
                ],
                "validation_month": (
                    f"{config['development_year']}-{fold_spec['validation_month']:02d}"
                ),
                "train_rows": int(len(train_indices)),
                "validation_rows": int(len(validation_indices)),
                "brier_score": float(score),
            }
        )

    result = {
        "experiment_id": config["experiment_id"],
        "primary_metric": "brier_score",
        "pooled_oof_brier_score": float(brier_score_loss(observed, predictions)),
        "per_fold": per_fold,
        "row_counts": {
            "development_january_june": int(len(frame)),
            "oof_validation": int(len(observed)),
        },
        "config_expectation": config["comparison"],
        "selected_model_explanation_method": (
            config["selected_model_explanation_method"]
        ),
        "tuned_best_params": tuned_best_params or None,
        "config": config,
        "deterministic_settings": {
            "random_state": config["random_state"],
            "randomized_search_n_iter": (
                config["model"]["search"]["n_iter"]
                if "search" in config["model"]
                else None
            ),
            "n_jobs": 1,
        },
    }
    result_path = config_path.with_name(f"{config_path.stem}.result.json")
    with result_path.open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    return result_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="Path to one JSON experiment config")
    args = parser.parse_args()
    try:
        result_path = run_experiment(args.config)
    except (ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(f"Wrote experiment result to {result_path}")


if __name__ == "__main__":
    main()
