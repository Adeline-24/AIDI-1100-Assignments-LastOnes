"""Prediction-time features shared by the training pipeline and Assignment 5."""

from collections.abc import Mapping
from datetime import date, datetime
import math
import re
from typing import Any


FEATURE_COLUMNS = (
    "zipcode",
    "lotarea",
    "bldgarea",
    "numfloors",
    "unitsres",
    "building_age",
)


def normalize_zipcode(value: Any) -> str | None:
    """Return a five-character ZIP string, or None for an invalid ZIP."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if re.fullmatch(r"\d+\.0+", text):
        text = text.split(".", 1)[0]
    if not text.isdigit() or len(text) > 5:
        return None
    text = text.zfill(5)
    return text if text != "00000" else None


def _number(value: Any) -> int | float | None:
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return int(number) if number.is_integer() else number


def _calendar_year(value: Any) -> int:
    if isinstance(value, datetime):
        return value.year
    if isinstance(value, date):
        return value.year
    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime().year
    return date.fromisoformat(str(value)[:10]).year


def build_features(pluto_record: Mapping[str, Any], sale_date: Any) -> dict[str, Any]:
    """Build the six A3 features from a PLUTO lot and proposed/sale date."""
    yearbuilt = _number(pluto_record.get("yearbuilt"))
    building_age = (
        _calendar_year(sale_date) - int(yearbuilt)
        if yearbuilt is not None and yearbuilt > 0
        else None
    )
    return {
        "zipcode": normalize_zipcode(pluto_record.get("zipcode")),
        "lotarea": _number(pluto_record.get("lotarea")),
        "bldgarea": _number(pluto_record.get("bldgarea")),
        "numfloors": _number(pluto_record.get("numfloors")),
        "unitsres": _number(pluto_record.get("unitsres")),
        "building_age": building_age,
    }
