import copy
import unittest
from pathlib import Path

from Project.src.run_experiment import (
    build_temporal_fold_indices,
    load_config,
    validate_config,
)


FOLDS = [
    {"train_months": [1, 2, 3], "validation_month": 4},
    {"train_months": [1, 2, 3, 4], "validation_month": 5},
    {"train_months": [1, 2, 3, 4, 5], "validation_month": 6},
]


def _config():
    return {
        "experiment_id": "test",
        "data_path": "../data/processed/labeled_sales_2025.csv",
        "target_column": "label",
        "date_column": "sale_date",
        "development_year": 2025,
        "development_months": [1, 2, 3, 4, 5, 6],
        "folds": copy.deepcopy(FOLDS),
        "features": [
            "zipcode",
            "lotarea",
            "bldgarea",
            "numfloors",
            "unitsres",
            "building_age",
        ],
        "model": {"type": "logistic_regression", "params": {"max_iter": 1000}},
        "random_state": 42,
        "selected_model_explanation_method": "SHAP",
        "comparison": {
            "question": "Does the model improve?",
            "expected_direction": "Lower Brier score.",
        },
    }


class ExperimentConfigTests(unittest.TestCase):
    def test_saved_configs_parse_and_forbidden_features_are_rejected(self):
        config_dir = Path(__file__).resolve().parents[1] / "experiments"
        for config_path in sorted(config_dir.glob("*.json")):
            if config_path.name.endswith(".result.json"):
                continue
            with self.subTest(config=config_path.name):
                self.assertEqual(
                    load_config(config_path)["development_months"],
                    [1, 2, 3, 4, 5, 6],
                )

        invalid = _config()
        invalid["features"].append("sale_price")
        with self.assertRaisesRegex(ValueError, "Forbidden"):
            validate_config(invalid)

    def test_config_requires_expanding_earlier_months(self):
        invalid = _config()
        invalid["folds"][0]["train_months"] = [1, 2, 4]
        with self.assertRaisesRegex(ValueError, "all earlier development months"):
            validate_config(invalid)


class TemporalFoldTests(unittest.TestCase):
    def test_each_validation_fold_uses_only_earlier_months_and_expands(self):
        months = [1, 1, 2, 3, 4, 5, 6]
        folds = build_temporal_fold_indices(months, FOLDS)

        self.assertEqual(len(folds), 3)
        for fold_spec, (train_indices, validation_indices) in zip(FOLDS, folds):
            train_months = {months[index] for index in train_indices}
            validation_months = {months[index] for index in validation_indices}
            self.assertEqual(train_months, set(fold_spec["train_months"]))
            self.assertEqual(validation_months, {fold_spec["validation_month"]})
            self.assertLess(max(train_months), min(validation_months))
        self.assertEqual(
            [len(train_indices) for train_indices, _ in folds],
            [4, 5, 6],
        )


if __name__ == "__main__":
    unittest.main()
