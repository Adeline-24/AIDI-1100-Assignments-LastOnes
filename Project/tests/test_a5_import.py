import tempfile
import unittest
from pathlib import Path

import pandas as pd

from Project.src.import_pluto import (
    OUTPUT_COLUMNS,
    import_pluto,
    normalize_address,
    normalize_bbl,
    process_pluto,
)


def _lot(**updates):
    row = {
        "borocode": "4",
        "block": "00123",
        "lot": "0045",
        "address": " 12-34, Main   St. ",
        "zipcode": "11004",
        "lotarea": "2500",
        "bldgarea": "1800",
        "numfloors": "2",
        "unitsres": "1",
        "yearbuilt": "2000",
    }
    row.update(updates)
    return row


class PlutoImportTests(unittest.TestCase):
    def test_normalizes_bbl_components_and_street_addresses(self):
        self.assertEqual(normalize_bbl("4.0", "00123.0", "45"), "4001230045")
        self.assertIsNone(normalize_bbl("6", "123", "45"))
        self.assertIsNone(normalize_bbl("4", "1.5", "45"))
        self.assertEqual(normalize_address(" 12-34, Main   St. "), "1234 MAIN ST")

    def test_processes_schema_and_preserves_missing_model_features(self):
        clean, rejects = process_pluto(
            pd.DataFrame([_lot(bldgarea="", numfloors=None, yearbuilt=" ")])
        )

        self.assertEqual(list(clean.columns), list(OUTPUT_COLUMNS))
        self.assertEqual(clean.loc[0, "bbl"], "4001230045")
        self.assertEqual(clean.loc[0, "address"], "1234 MAIN ST")
        self.assertEqual(clean.loc[0, "address_key"], "1234 MAIN ST")
        self.assertEqual(clean.loc[0, "zipcode"], "11004")
        self.assertTrue(pd.isna(clean.loc[0, "bldgarea"]))
        self.assertTrue(pd.isna(clean.loc[0, "numfloors"]))
        self.assertTrue(pd.isna(clean.loc[0, "yearbuilt"]))
        self.assertEqual(clean.loc[0, "pluto_version"], "24v2")
        self.assertTrue(rejects.empty)

    def test_rejects_invalid_values_and_all_rows_with_duplicate_bbl(self):
        clean, rejects = process_pluto(
            pd.DataFrame(
                [
                    _lot(lotarea="-1"),
                    _lot(address=""),
                    _lot(lot="46", bldgarea="not-a-number"),
                    _lot(lot="48", lotarea=""),
                    _lot(block="123", lot="8"),
                    _lot(block="123.5"),
                    _lot(lot="47", zipcode="not a zip"),
                ]
            )
        )

        self.assertEqual(clean["bbl"].tolist(), ["4001230008"])
        reasons = rejects["reject_reason"].tolist()
        self.assertTrue(any("lotarea must be non-negative" in reason for reason in reasons))
        self.assertTrue(any("lotarea is required" in reason for reason in reasons))
        self.assertTrue(any("address is missing" in reason for reason in reasons))
        self.assertTrue(any("bldgarea is not numeric" in reason for reason in reasons))
        self.assertTrue(any("zipcode must normalize" in reason for reason in reasons))
        self.assertEqual(sum("duplicate BBL" in reason for reason in reasons), 2)
        self.assertTrue(any("block, or lot" in reason for reason in reasons))

    def test_import_records_reject_reason_and_rerun_replaces_outputs(self):
        project_tests = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(dir=project_tests) as directory:
            root = Path(directory)
            source = root / "source.csv"
            output = root / "clean.csv"
            rejected = root / "rejects.csv"
            pd.DataFrame(
                [
                    _lot(),
                    _lot(lot="46", lotarea="-1"),
                    _lot(),
                    _lot(lot="47"),
                ]
            ).to_csv(source, index=False)

            clean_count, reject_count = import_pluto(
                source, output, rejected, chunksize=1
            )
            first_clean = output.read_text(encoding="utf-8")
            first_rejects = rejected.read_text(encoding="utf-8")
            rerun_clean_count, rerun_reject_count = import_pluto(
                source, output, rejected, chunksize=1
            )

            self.assertEqual(clean_count, 1)
            self.assertEqual(reject_count, 3)
            self.assertEqual(rerun_clean_count, 1)
            self.assertEqual(rerun_reject_count, 3)
            self.assertIn("lotarea must be non-negative", first_rejects)
            self.assertEqual(first_rejects.count("duplicate BBL"), 2)
            self.assertEqual(
                pd.read_csv(rejected)["source_row"].tolist(),
                [2, 3, 4],
            )
            self.assertEqual(output.read_text(encoding="utf-8"), first_clean)
            self.assertEqual(rejected.read_text(encoding="utf-8"), first_rejects)


if __name__ == "__main__":
    unittest.main()
