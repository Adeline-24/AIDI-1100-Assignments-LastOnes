"""Build the 2025 labelled-sales CSV from the source workbooks and PLUTO.

Run from the repository root with:
    python -m Project.src.build_dataset
"""

from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
from typing import Any

import numpy as np
import pandas as pd

from .features import FEATURE_COLUMNS, build_features, normalize_zipcode


WORKBOOK_COLUMNS = (
    "SALE DATE",
    "SALE PRICE",
    "BUILDING CLASS CATEGORY",
    "BOROUGH",
    "BLOCK",
    "LOT",
)
PLUTO_COLUMNS = (
    "borocode",
    "block",
    "lot",
    "zipcode",
    "lotarea",
    "bldgarea",
    "numfloors",
    "unitsres",
    "yearbuilt",
)
KEY_COLUMNS = ("_borough_key", "_block_key", "_lot_key")
OUTPUT_METADATA_COLUMNS = (
    "sale_date",
    "sale_price",
    "comparison_count",
    "comparison_median",
)
LABEL_COLUMN = "label"
DEFAULT_OUTPUT = Path("Project/data/processed/labeled_sales_2025.csv")

_BOROUGH_CODES = {
    "MANHATTAN": "1",
    "BRONX": "2",
    "BROOKLYN": "3",
    "QUEENS": "4",
    "STATEN ISLAND": "5",
}


def _integer_key(value: Any) -> str | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    if not number.is_finite() or number < 0 or number != number.to_integral_value():
        return None
    return str(int(number))


def normalize_borough(value: Any) -> str | None:
    """Normalize workbook names and numeric borough codes to PLUTO codes."""
    if value is None or pd.isna(value):
        return None
    text = re.sub(r"\s+", " ", str(value).strip().upper())
    if text in _BOROUGH_CODES:
        return _BOROUGH_CODES[text]
    return _integer_key(text)


def normalize_join_key(borough: Any, block: Any, lot: Any) -> tuple[str, str, str] | None:
    """Normalize BBL parts so workbook and PLUTO values join consistently."""
    normalized = (normalize_borough(borough), _integer_key(block), _integer_key(lot))
    return normalized if all(part is not None for part in normalized) else None


def _category_code(value: Any) -> str | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    match = re.match(r"^(0?[1-3])(?:\D|$)", text)
    return match.group(1).zfill(2) if match else None


def _sale_price(value: Any) -> float:
    if value is None or pd.isna(value):
        return np.nan
    text = str(value).strip().replace("$", "").replace(",", "")
    return pd.to_numeric(text, errors="coerce")


def _add_join_keys(frame: pd.DataFrame, borough: str, block: str, lot: str) -> pd.DataFrame:
    result = frame.copy()
    keys = [
        normalize_join_key(borough_value, block_value, lot_value)
        for borough_value, block_value, lot_value in zip(
            result[borough], result[block], result[lot]
        )
    ]
    for index, key_column in enumerate(KEY_COLUMNS):
        result[key_column] = [key[index] if key else None for key in keys]
    return result


def read_sales_workbook(path: Path) -> pd.DataFrame:
    """Read the selected fields from the workbook whose headers are on row 7."""
    sales = pd.read_excel(
        path,
        header=6,
        usecols=list(WORKBOOK_COLUMNS),
        dtype=str,
    )
    sales["sale_date"] = pd.to_datetime(sales["SALE DATE"], errors="coerce").dt.normalize()
    sales["sale_price"] = sales["SALE PRICE"].map(_sale_price)
    sales["_category_code"] = sales["BUILDING CLASS CATEGORY"].map(_category_code)
    eligible = sales.loc[
        sales["_category_code"].isin(("01", "02", "03"))
        & sales["sale_price"].ge(10_000)
        & sales["sale_date"].notna()
    ].copy()
    return _add_join_keys(eligible, "BOROUGH", "BLOCK", "LOT")


def read_pluto(path: Path) -> pd.DataFrame:
    """Read PLUTO fields and normalize valid BBL and ZIP values."""
    pluto = pd.read_csv(path, usecols=list(PLUTO_COLUMNS), dtype=str, low_memory=False)
    pluto = _add_join_keys(pluto, "borocode", "block", "lot")
    pluto["zipcode"] = pluto["zipcode"].map(normalize_zipcode)
    pluto = pluto.loc[
        pluto[list(KEY_COLUMNS)].notna().all(axis=1) & pluto["zipcode"].notna()
    ].copy()
    duplicate_keys = pluto.duplicated(list(KEY_COLUMNS), keep=False)
    if duplicate_keys.any():
        raise ValueError("PLUTO contains duplicate normalized borough/block/lot keys")
    return pluto


def join_eligible_sales(sales: pd.DataFrame, pluto: pd.DataFrame) -> pd.DataFrame:
    """Join eligible workbook sales to one PLUTO lot with a valid ZIP."""
    pluto_fields = pluto[list(KEY_COLUMNS) + list(PLUTO_COLUMNS[3:])]
    joined = sales.merge(pluto_fields, on=list(KEY_COLUMNS), how="inner", validate="many_to_one")
    return joined.loc[joined["zipcode"].notna()].copy()


def label_2025_sales(joined_sales: pd.DataFrame, minimum_comparisons: int = 20) -> pd.DataFrame:
    """Label 2025 rows using same-ZIP eligible sales in the prior 12 months.

    The start boundary is inclusive; the sale date itself and any later sale are
    excluded. The joined 2024 rows remain available as comparison history.
    """
    history = joined_sales.loc[
        joined_sales["sale_date"].notna()
        & joined_sales["sale_price"].notna()
        & joined_sales["zipcode"].notna()
    ].copy()
    output: list[dict[str, Any]] = []

    for zipcode, zip_sales in history.groupby("zipcode", sort=False):
        zip_sales = zip_sales.sort_values("sale_date", kind="stable").reset_index(drop=True)
        dates = zip_sales["sale_date"].to_numpy(dtype="datetime64[ns]")
        prices = zip_sales["sale_price"].to_numpy(dtype=float)
        target_positions = np.flatnonzero(zip_sales["sale_date"].dt.year.to_numpy() == 2025)

        for position in target_positions:
            sale_date = zip_sales.at[position, "sale_date"]
            start_date = sale_date - pd.DateOffset(months=12)
            left = int(np.searchsorted(dates, np.datetime64(start_date), side="left"))
            right = int(np.searchsorted(dates, np.datetime64(sale_date), side="left"))
            comparison_prices = prices[left:right]
            count = len(comparison_prices)
            if count < minimum_comparisons:
                continue

            sale = zip_sales.iloc[position]
            median = float(np.median(comparison_prices))
            features = build_features(sale, sale_date)
            output.append(
                {
                    "sale_date": sale_date.date().isoformat(),
                    "sale_price": float(sale["sale_price"]),
                    **features,
                    "comparison_count": count,
                    "comparison_median": median,
                    LABEL_COLUMN: int(float(sale["sale_price"]) > median),
                }
            )

    columns = list(OUTPUT_METADATA_COLUMNS[:2]) + list(FEATURE_COLUMNS) + [
        "comparison_count",
        "comparison_median",
        LABEL_COLUMN,
    ]
    return pd.DataFrame(output, columns=columns).sort_values(
        "sale_date", kind="stable", ignore_index=True
    )


def dataset_summary(joined_sales: pd.DataFrame, labeled_sales: pd.DataFrame) -> dict[str, Any]:
    """Summarize the assignment's reference-count checks without scoring models."""
    joined_2025 = joined_sales.loc[joined_sales["sale_date"].dt.year == 2025]
    sale_dates = pd.to_datetime(labeled_sales["sale_date"], errors="coerce")
    labels = labeled_sales[LABEL_COLUMN]
    development = sale_dates.dt.month.le(6)
    holdout = sale_dates.dt.month.ge(7)

    def positive_share(mask: pd.Series) -> float | None:
        return float(labels.loc[mask].mean()) if bool(mask.any()) else None

    return {
        "eligible_2025_joined": int(len(joined_2025)),
        "labeled_2025": int(len(labeled_sales)),
        "development_rows": int(development.sum()),
        "development_positive_share": positive_share(development),
        "holdout_rows": int(holdout.sum()),
        "holdout_positive_share": positive_share(holdout),
    }


def _format_share(share: float | None) -> str:
    return f"{share:.1%}" if share is not None else "n/a"


def rebuild_dataset(repository_root: Path, output_path: Path = DEFAULT_OUTPUT) -> pd.DataFrame:
    """Rebuild the labelled dataset; 2024 rows are retained in history only."""
    raw_dir = repository_root / "Project" / "data" / "raw"
    sales_2024 = read_sales_workbook(raw_dir / "2024_queens.xlsx")
    sales_2025 = read_sales_workbook(raw_dir / "2025_queens.xlsx")
    pluto_path = raw_dir / "pluto_24v2" / "pluto_24v2.csv"
    if not pluto_path.exists():
        pluto_path = raw_dir / "nyc_pluto_24v2.csv"
    pluto = read_pluto(pluto_path)
    joined = join_eligible_sales(pd.concat([sales_2024, sales_2025], ignore_index=True), pluto)
    labeled = label_2025_sales(joined)

    destination = output_path if output_path.is_absolute() else repository_root / output_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    labeled.to_csv(destination, index=False)
    print(f"Wrote {len(labeled)} labeled 2025 sales to {destination}")
    summary = dataset_summary(joined, labeled)
    print(f"Eligible 2025 sales joined to PLUTO: {summary['eligible_2025_joined']}")
    print(
        f"January-June: {summary['development_rows']} rows, "
        f"{_format_share(summary['development_positive_share'])} positive"
    )
    print(
        f"July-December: {summary['holdout_rows']} rows, "
        f"{_format_share(summary['holdout_positive_share'])} positive"
    )
    return labeled


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"CSV output path (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args()
    repository_root = Path(__file__).resolve().parents[2]
    rebuild_dataset(repository_root, args.output)


if __name__ == "__main__":
    main()
