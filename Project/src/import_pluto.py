"""Import PLUTO 24v2 lots into an address-ready, validated CSV.

Run from the repository root with:
    python -m Project.src.import_pluto
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import tempfile
from typing import Any

import pandas as pd

from .features import normalize_zipcode


PLUTO_VERSION = "24v2"
DEFAULT_SOURCE = Path("Project/data/raw/pluto_24v2/pluto_24v2.csv")
DEFAULT_OUTPUT = Path("Project/data/processed/pluto_lots_24v2.csv")
DEFAULT_REJECTS = Path("Project/data/processed/pluto_24v2_rejects.csv")

SOURCE_COLUMNS = (
    "borocode",
    "block",
    "lot",
    "address",
    "zipcode",
    "lotarea",
    "bldgarea",
    "numfloors",
    "unitsres",
    "yearbuilt",
)
FEATURE_COLUMNS = ("lotarea", "bldgarea", "numfloors", "unitsres", "yearbuilt")
INTEGER_FEATURES = frozenset(("unitsres", "yearbuilt"))
OUTPUT_COLUMNS = (
    "bbl",
    "address",
    "address_key",
    "zipcode",
    "lotarea",
    "bldgarea",
    "numfloors",
    "unitsres",
    "yearbuilt",
    "pluto_version",
)
_REJECT_COLUMNS = ("source_row", "bbl", *SOURCE_COLUMNS, "reject_reason")


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    missing = pd.isna(value)
    return bool(missing) if not hasattr(missing, "__len__") else False


def _component(value: Any, minimum: int, maximum: int) -> int | None:
    """Parse an integral BBL part, including numeric CSV strings like ``"12.0"``."""
    if _is_missing(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    if (
        not number.is_finite()
        or number != number.to_integral_value()
        or number < minimum
        or number > maximum
    ):
        return None
    return int(number)


def normalize_bbl(borough: Any, block: Any, lot: Any) -> str | None:
    """Return a zero-padded 10-digit BBL, or ``None`` for invalid components."""
    borough_number = _component(borough, 1, 5)
    block_number = _component(block, 1, 99_999)
    lot_number = _component(lot, 0, 9_999)
    if borough_number is None or block_number is None or lot_number is None:
        return None
    return f"{borough_number}{block_number:05d}{lot_number:04d}"


def normalize_address(value: Any) -> str | None:
    """Uppercase an address and remove punctuation and repeated whitespace."""
    if _is_missing(value):
        return None
    text = str(value).strip().upper()
    text = "".join(character for character in text if character.isalnum() or character.isspace())
    normalized = re.sub(r"\s+", " ", text).strip()
    return normalized or None


def _parse_feature(value: Any, column: str) -> tuple[int | float | None, str | None]:
    if _is_missing(value) or (isinstance(value, str) and not value.strip()):
        if column == "lotarea":
            return None, "lotarea is required"
        return None, None
    try:
        number = Decimal(str(value).strip())
    except InvalidOperation:
        return None, f"{column} is not numeric"
    if not number.is_finite():
        return None, f"{column} must be finite"
    if column in INTEGER_FEATURES and number != number.to_integral_value():
        return None, f"{column} must be an integer"
    if column == "lotarea" and number < 0:
        return None, "lotarea must be non-negative"
    if number == number.to_integral_value():
        return int(number), None
    return float(number), None


def process_pluto(
    frame: pd.DataFrame,
    duplicate_bbl_counts: Mapping[str, int] | None = None,
    source_row_start: int = 2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate synthetic or loaded PLUTO rows into clean records and rejects.

    Every row sharing a valid BBL is rejected, rather than choosing an
    arbitrary record. Optional numeric features remain missing for A4's imputer.
    """
    missing_columns = [column for column in SOURCE_COLUMNS if column not in frame.columns]
    if missing_columns:
        raise ValueError(f"PLUTO input is missing required columns: {', '.join(missing_columns)}")

    candidates: list[dict[str, Any]] = []
    local_bbl_counts: dict[str, int] = {}
    for source_row, raw in enumerate(
        frame.to_dict(orient="records"), start=source_row_start
    ):
        bbl = normalize_bbl(raw["borocode"], raw["block"], raw["lot"])
        if bbl is not None and duplicate_bbl_counts is None:
            local_bbl_counts[bbl] = local_bbl_counts.get(bbl, 0) + 1
        address = normalize_address(raw["address"])
        zipcode = normalize_zipcode(raw["zipcode"])
        reasons: list[str] = []
        if bbl is None:
            reasons.append("borough, block, or lot is outside the valid BBL component range")
        if address is None:
            reasons.append("address is missing or empty after normalization")
        if zipcode is None:
            reasons.append("zipcode must normalize to a five-digit ZIP")

        features: dict[str, int | float | None] = {}
        for column in FEATURE_COLUMNS:
            value, error = _parse_feature(raw[column], column)
            features[column] = value
            if error:
                reasons.append(error)

        candidates.append(
            {
                "source_row": source_row,
                "raw": raw,
                "bbl": bbl,
                "address": address,
                "zipcode": zipcode,
                "features": features,
                "reasons": reasons,
            }
        )

    clean_rows: list[dict[str, Any]] = []
    reject_rows: list[dict[str, Any]] = []
    for candidate in candidates:
        bbl = candidate["bbl"]
        duplicate_count = (
            duplicate_bbl_counts.get(bbl, 0)
            if duplicate_bbl_counts is not None and bbl is not None
            else local_bbl_counts.get(bbl, 0)
        )
        if duplicate_count > 1:
            candidate["reasons"].append(
                f"duplicate BBL {bbl} appears {duplicate_count} times in source"
            )
        if candidate["reasons"]:
            rejected = {
                "source_row": candidate["source_row"],
                "bbl": bbl,
                **{column: candidate["raw"].get(column) for column in SOURCE_COLUMNS},
                "reject_reason": "; ".join(candidate["reasons"]),
            }
            reject_rows.append(rejected)
            continue

        address = candidate["address"]
        clean_rows.append(
            {
                "bbl": bbl,
                "address": address,
                "address_key": address,
                "zipcode": candidate["zipcode"],
                **candidate["features"],
                "pluto_version": PLUTO_VERSION,
            }
        )

    return (
        pd.DataFrame(clean_rows, columns=OUTPUT_COLUMNS),
        pd.DataFrame(reject_rows, columns=_REJECT_COLUMNS),
    )


def _read_pluto_chunks(path: Path, chunksize: int):
    return pd.read_csv(
        path,
        usecols=list(SOURCE_COLUMNS),
        dtype=str,
        low_memory=False,
        chunksize=chunksize,
    )


def _count_source_bbls(path: Path, chunksize: int) -> dict[str, int]:
    counts: dict[str, int] = {}
    for frame in pd.read_csv(
        path,
        usecols=["borocode", "block", "lot"],
        dtype=str,
        low_memory=False,
        chunksize=chunksize,
    ):
        for borough, block, lot in frame[["borocode", "block", "lot"]].itertuples(
            index=False, name=None
        ):
            bbl = normalize_bbl(borough, block, lot)
            if bbl is not None:
                counts[bbl] = counts.get(bbl, 0) + 1
    return counts


def import_pluto(
    source_path: Path = DEFAULT_SOURCE,
    output_path: Path = DEFAULT_OUTPUT,
    rejects_path: Path = DEFAULT_REJECTS,
    chunksize: int = 50_000,
) -> tuple[int, int]:
    """Stream, validate, and replace clean/reject CSVs; return row counts."""
    if output_path.resolve() == rejects_path.resolve():
        raise ValueError("Clean and rejects outputs must be different files")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rejects_path.parent.mkdir(parents=True, exist_ok=True)
    clean_temp_path: Path | None = None
    reject_temp_path: Path | None = None
    clean_count = 0
    reject_count = 0
    wrote_chunk = False
    try:
        with tempfile.NamedTemporaryFile(
            dir=output_path.parent, suffix=".tmp", delete=False
        ) as clean_temp_file:
            clean_temp_path = Path(clean_temp_file.name)
        with tempfile.NamedTemporaryFile(
            dir=rejects_path.parent, suffix=".tmp", delete=False
        ) as reject_temp_file:
            reject_temp_path = Path(reject_temp_file.name)

        duplicate_counts = _count_source_bbls(source_path, chunksize)
        source_row_start = 2
        for frame in _read_pluto_chunks(source_path, chunksize):
            clean, rejects = process_pluto(
                frame,
                duplicate_counts,
                source_row_start,
            )
            mode = "a" if wrote_chunk else "w"
            clean.to_csv(clean_temp_path, mode=mode, header=not wrote_chunk, index=False)
            rejects.to_csv(reject_temp_path, mode=mode, header=not wrote_chunk, index=False)
            clean_count += len(clean)
            reject_count += len(rejects)
            source_row_start += len(frame)
            wrote_chunk = True

        if not wrote_chunk:
            pd.DataFrame(columns=OUTPUT_COLUMNS).to_csv(clean_temp_path, index=False)
            pd.DataFrame(columns=_REJECT_COLUMNS).to_csv(reject_temp_path, index=False)

        clean_temp_path.replace(output_path)
        reject_temp_path.replace(rejects_path)
    finally:
        if clean_temp_path is not None and clean_temp_path.exists():
            clean_temp_path.unlink()
        if reject_temp_path is not None and reject_temp_path.exists():
            reject_temp_path.unlink()

    return clean_count, reject_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--rejects", type=Path, default=DEFAULT_REJECTS)
    args = parser.parse_args()
    repository_root = Path(__file__).resolve().parents[2]

    def resolve(path: Path) -> Path:
        return path if path.is_absolute() else repository_root / path

    clean_count, reject_count = import_pluto(
        resolve(args.source),
        resolve(args.output),
        resolve(args.rejects),
    )
    print(f"Wrote {clean_count} clean PLUTO lots to {resolve(args.output)}")
    print(f"Wrote {reject_count} rejected PLUTO rows to {resolve(args.rejects)}")


if __name__ == "__main__":
    main()
