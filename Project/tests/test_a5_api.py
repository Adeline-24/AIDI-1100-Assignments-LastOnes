import json
import unittest
from datetime import date
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from Project.src.api import create_app
from Project.src.features import FEATURE_COLUMNS, build_features


class TinyClassifier:
    classes_ = [0, 1]

    def __init__(self, probability=0.75):
        self.probability = probability
        self.received_features = None

    def predict_proba(self, features):
        self.received_features = features.copy()
        return [[1 - self.probability, self.probability]]


def _lot(
    bbl="4000010001",
    address="10 Example Street",
    address_key="10 EXAMPLE STREET",
):
    return {
        "bbl": bbl,
        "address": address,
        "address_key": address_key,
        "zipcode": "11101",
        "lotarea": "2500",
        "bldgarea": "1800",
        "numfloors": "2",
        "unitsres": "1",
        "yearbuilt": "2000",
        "pluto_version": "24v2",
    }


def _normalizer(address):
    return " ".join(address.upper().split())


class PredictionApiTests(unittest.TestCase):
    def setUp(self):
        self.model = TinyClassifier()
        self.metadata = {
            "version": "test-model-v1",
            "features": list(FEATURE_COLUMNS),
        }

    def client_for(self, lots):
        app = create_app(
            pluto_data=pd.DataFrame(lots, dtype=str),
            model=self.model,
            metadata=self.metadata,
            address_normalizer=_normalizer,
        )
        return TestClient(app)

    def test_prediction_uses_shared_features_in_metadata_order(self):
        lot = _lot(
            address="174 SEA GRASS LANE",
            address_key="174 SEA GRASS LANE",
        )
        with self.client_for([lot]) as client:
            response = client.post(
                "/predict",
                json={
                    "address": "174 SEA GRASS LANE, Queens, NY 11692",
                    "sale_date": "2025-04-03",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "probability_above_median": 0.75,
                "predicted_class": "above_median",
                "decision_threshold": 0.5,
                "model_version": "test-model-v1",
                "pluto_version": "24v2",
                "bbl": "4000010001",
            },
        )
        self.assertEqual(
            list(self.model.received_features.columns),
            list(FEATURE_COLUMNS),
        )
        expected = build_features(lot, date(2025, 4, 3))
        self.assertEqual(
            self.model.received_features.iloc[0].to_dict(),
            {name: expected[name] for name in FEATURE_COLUMNS},
        )

    def test_build_features_matches_saved_parity_example(self):
        project_dir = Path(__file__).resolve().parents[1]
        parity_path = project_dir / "artifacts" / "selected_random_forest.parity.json"
        with parity_path.open(encoding="utf-8") as handle:
            parity = json.load(handle)

        actual = build_features(
            parity["raw_pluto_inputs"],
            date.fromisoformat(parity["sale_date"]),
        )

        self.assertEqual(actual, parity["features"])

    def test_probability_equal_to_threshold_is_above_median(self):
        self.model = TinyClassifier(probability=0.5)
        with self.client_for([_lot()]) as client:
            response = client.post(
                "/predict",
                json={"address": "10 Example Street", "sale_date": "2025-04-03"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["predicted_class"], "above_median")

    def test_missing_exact_match_returns_404(self):
        with self.client_for([_lot()]) as client:
            response = client.post(
                "/predict",
                json={"address": "10 Example Avenue", "sale_date": "2025-04-03"},
            )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "No PLUTO lot matched the normalized address. "
            "Check the street address and try again.",
        )

    def test_ambiguous_exact_matches_return_409(self):
        with self.client_for(
            [
                _lot(bbl="4000010001"),
                _lot(bbl="4000010002", address="10 Example Street, Unit 2"),
            ]
        ) as client:
            response = client.post(
                "/predict",
                json={"address": "10 Example Street", "sale_date": "2025-04-03"},
            )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            response.json()["detail"],
            "Multiple PLUTO lots matched the normalized address. "
            "Provide a more specific address supported by PLUTO.",
        )

    def test_invalid_request_returns_422(self):
        with self.client_for([_lot()]) as client:
            response = client.post(
                "/predict",
                json={"address": "10 Example Street", "sale_date": "not-a-date"},
            )

        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            response.json(),
            {"detail": "sale_date must be a valid ISO date (YYYY-MM-DD)."},
        )

    def test_existing_add_endpoint_is_preserved(self):
        with self.client_for([_lot()]) as client:
            response = client.get("/add", params={"x": 3, "y": 4})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"sum": 7})


if __name__ == "__main__":
    unittest.main()
