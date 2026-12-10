import unittest

import pandas as pd

from Project.src.build_dataset import dataset_summary, label_2025_sales, normalize_join_key
from Project.src.features import FEATURE_COLUMNS, build_features


def _row(date, price, zipcode="11101", yearbuilt="2000"):
    return {
        "sale_date": pd.Timestamp(date),
        "sale_price": price,
        "zipcode": zipcode,
        "lotarea": "2500",
        "bldgarea": "1800",
        "numfloors": "2",
        "unitsres": "1",
        "yearbuilt": yearbuilt,
    }


class LabelWindowTests(unittest.TestCase):
    def test_includes_twelve_month_boundary_and_excludes_previous_day(self):
        rows = [_row("2024-01-15", 100_000) for _ in range(20)]
        rows.extend([_row("2024-01-14", 1_000_000), _row("2025-01-15", 150_000)])

        labeled = label_2025_sales(pd.DataFrame(rows))

        self.assertEqual(len(labeled), 1)
        self.assertEqual(labeled.iloc[0]["comparison_count"], 20)
        self.assertEqual(labeled.iloc[0]["label"], 1)

    def test_omits_target_with_fewer_than_twenty_comparisons(self):
        rows = [_row("2024-06-01", 100_000) for _ in range(19)]
        rows.extend(_row("2025-06-01", 200_000) for _ in range(20))

        self.assertTrue(label_2025_sales(pd.DataFrame(rows)).empty)

    def test_excludes_same_day_sales_and_uses_strict_median_comparison(self):
        rows = [_row("2024-03-01", 100_000) for _ in range(20)]
        rows.extend(
            [
                _row("2025-03-01", 100_000),
                _row("2025-03-01", 100_001),
                _row("2025-03-01", 5_000_000),
            ]
        )

        labeled = label_2025_sales(pd.DataFrame(rows))

        self.assertEqual(labeled["comparison_count"].tolist(), [20, 20, 20])
        self.assertEqual(labeled["label"].tolist(), [0, 1, 1])

    def test_dataset_summary_reports_reference_periods(self):
        joined = pd.DataFrame(
            {"sale_date": pd.to_datetime(["2025-02-01", "2025-08-01"])}
        )
        labeled = pd.DataFrame(
            {
                "sale_date": ["2025-02-01", "2025-08-01"],
                "label": [1, 0],
            }
        )

        summary = dataset_summary(joined, labeled)

        self.assertEqual(summary["eligible_2025_joined"], 2)
        self.assertEqual(summary["labeled_2025"], 2)
        self.assertEqual(summary["development_rows"], 1)
        self.assertEqual(summary["development_positive_share"], 1.0)
        self.assertEqual(summary["holdout_rows"], 1)
        self.assertEqual(summary["holdout_positive_share"], 0.0)


class FeatureTests(unittest.TestCase):
    def test_building_age_uses_sale_year_and_unknown_years_remain_missing(self):
        sale_date = pd.Timestamp("2025-04-03")
        known = build_features({"zipcode": "11004", "yearbuilt": "1980"}, sale_date)
        zero = build_features({"zipcode": "11004", "yearbuilt": "0"}, sale_date)
        missing = build_features({"zipcode": "11004", "yearbuilt": None}, sale_date)

        self.assertEqual(known["building_age"], 45)
        self.assertIsNone(zero["building_age"])
        self.assertIsNone(missing["building_age"])
        self.assertEqual(
            tuple(known),
            FEATURE_COLUMNS,
        )

    def test_normalizes_borough_and_numeric_bbl_parts(self):
        self.assertEqual(
            normalize_join_key(" Queens ", "001234.0", "00056"),
            normalize_join_key("4", 1234, 56.0),
        )
        self.assertIsNone(normalize_join_key("Queens", None, 56))
