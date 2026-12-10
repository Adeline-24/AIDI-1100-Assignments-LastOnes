"""Compare A4 feature distributions between the first and second halves of 2025."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


FEATURE_COLUMNS = ("lotarea", "building_age", "zipcode")
CSV_COLUMNS = ("sale_date", *FEATURE_COLUMNS)
QUANTILE_BIN_COUNT = 10
EPSILON = 1e-6


def numeric_psi(reference, comparison):
    """Calculate PSI using decile edges learned exclusively from reference data."""
    reference = pd.to_numeric(reference, errors="coerce").dropna().astype(float)
    comparison = pd.to_numeric(comparison, errors="coerce").dropna().astype(float)
    if reference.empty:
        raise ValueError("Reference data has no valid values for a numeric feature.")

    quantiles = np.linspace(0, 1, QUANTILE_BIN_COUNT + 1)
    quantile_edges = np.quantile(reference.to_numpy(), quantiles)
    unique_edges = np.unique(quantile_edges)
    internal_edges = unique_edges[1:-1]
    bin_edges = np.concatenate(([-np.inf], internal_edges, [np.inf]))
    bin_count = len(bin_edges) - 1

    reference_bins = np.searchsorted(internal_edges, reference.to_numpy(), side="left")
    comparison_bins = np.searchsorted(internal_edges, comparison.to_numpy(), side="left")
    reference_counts = np.bincount(reference_bins, minlength=bin_count)
    comparison_counts = np.bincount(comparison_bins, minlength=bin_count)

    return _result(
        reference_counts,
        comparison_counts,
        len(reference),
        len(comparison),
        [
            {
                "index": index,
                "interval": (
                    f"({_edge_text(bin_edges[index])}, "
                    f"{_edge_text(bin_edges[index + 1])}]"
                ),
            }
            for index in range(bin_count)
        ],
        {
            "method": "reference-period quantile bins",
            "quantile_count_requested": QUANTILE_BIN_COUNT,
            "quantiles": [float(value) for value in quantiles],
            "quantile_edges": [float(value) for value in unique_edges],
            "reference_minimum": float(reference.min()),
            "reference_maximum": float(reference.max()),
            "edge_rule": "right-closed; values outside reference range enter outer bins",
            "duplicate_edges_removed": len(quantile_edges) - len(unique_edges),
        },
    )


def zipcode_psi(reference, comparison):
    """Calculate PSI for reference-period top-ten ZIPs and a pooled other bin."""
    reference = _clean_zipcodes(reference).dropna()
    comparison = _clean_zipcodes(comparison).dropna()
    reference_counts_by_zip = reference.value_counts().to_dict()
    top_zips = sorted(
        reference_counts_by_zip,
        key=lambda zipcode: (-int(reference_counts_by_zip[zipcode]), zipcode),
    )[:10]
    categories = top_zips + ["other"]
    reference_counts = [
        int(reference.eq(zipcode).sum()) for zipcode in top_zips
    ] + [int((~reference.isin(top_zips)).sum())]
    comparison_counts = [
        int(comparison.eq(zipcode).sum()) for zipcode in top_zips
    ] + [int((~comparison.isin(top_zips)).sum())]

    return _result(
        np.asarray(reference_counts),
        np.asarray(comparison_counts),
        len(reference),
        len(comparison),
        [{"index": index, "category": category} for index, category in enumerate(categories)],
        {
            "method": "reference-period top-ten ZIPs; all remaining ZIPs pooled as other",
            "top_ten_zip_selection": "highest frequency in Jan-Jun 2025; ties sorted by ZIP",
            "top_ten_zips": top_zips,
        },
    )


def _result(reference_counts, comparison_counts, reference_n, comparison_n, bins, details):
    reference_proportions = (
        (reference_counts + EPSILON) / (reference_n + EPSILON * len(bins))
    )
    comparison_proportions = (
        (comparison_counts + EPSILON) / (comparison_n + EPSILON * len(bins))
    )
    contributions = (comparison_proportions - reference_proportions) * np.log(
        comparison_proportions / reference_proportions
    )
    return {
        "psi": float(contributions.sum()),
        "sample_counts": {
            "reference": int(reference_n),
            "comparison": int(comparison_n),
        },
        "bins": [
            {
                **bin_detail,
                "reference_count": int(reference_counts[index]),
                "comparison_count": int(comparison_counts[index]),
                "reference_proportion": float(reference_proportions[index]),
                "comparison_proportion": float(comparison_proportions[index]),
                "psi_contribution": float(contributions[index]),
            }
            for index, bin_detail in enumerate(bins)
        ],
        "binning": details,
    }


def _edge_text(value):
    if np.isneginf(value):
        return "-inf"
    if np.isposinf(value):
        return "inf"
    return format(float(value), ".15g")


def _clean_zipcodes(values):
    cleaned = values.astype("string").str.strip()
    return cleaned.mask(cleaned.eq(""), pd.NA)


def main():
    project_dir = Path(__file__).resolve().parents[1]
    input_path = project_dir / "data" / "processed" / "labeled_sales_2025.csv"
    output_path = project_dir / "reports" / "feature_drift_psi.json"

    # Read only the approved date and feature columns; no target or prediction data.
    frame = pd.read_csv(
        input_path,
        usecols=list(CSV_COLUMNS),
        dtype={"zipcode": "string"},
    )
    parsed_dates = pd.to_datetime(frame["sale_date"], errors="coerce")
    valid_2025 = parsed_dates.notna() & parsed_dates.dt.year.eq(2025)
    in_scope = frame.loc[valid_2025].copy()
    in_scope["sale_date"] = parsed_dates.loc[valid_2025]
    reference = in_scope.loc[in_scope["sale_date"].dt.month.between(1, 6)]
    comparison = in_scope.loc[in_scope["sale_date"].dt.month.between(7, 12)]

    feature_results = {}
    for feature in ("lotarea", "building_age"):
        reference_values = pd.to_numeric(reference[feature], errors="coerce")
        comparison_values = pd.to_numeric(comparison[feature], errors="coerce")
        feature_results[feature] = numeric_psi(reference_values, comparison_values)
        feature_results[feature]["excluded_missing_or_invalid"] = {
            "reference": int(reference_values.isna().sum()),
            "comparison": int(comparison_values.isna().sum()),
        }

    reference_zipcodes = _clean_zipcodes(reference["zipcode"])
    comparison_zipcodes = _clean_zipcodes(comparison["zipcode"])
    feature_results["zipcode"] = zipcode_psi(reference_zipcodes, comparison_zipcodes)
    feature_results["zipcode"]["excluded_missing_or_invalid"] = {
        "reference": int(reference_zipcodes.isna().sum()),
        "comparison": int(comparison_zipcodes.isna().sum()),
    }

    caveats = []
    for feature, result in feature_results.items():
        excluded = result["excluded_missing_or_invalid"]
        if excluded["reference"] or excluded["comparison"]:
            caveats.append(
                f"{feature}: missing or invalid values excluded from PSI "
                f"(Jan-Jun {excluded['reference']}; Jul-Dec {excluded['comparison']})."
            )
    lotarea_edges = feature_results["lotarea"]["binning"]["quantile_edges"]
    if len(lotarea_edges) >= 2 and lotarea_edges[-1] > 1000 * lotarea_edges[-2]:
        caveats.append(
            "lotarea: the upper reference quantile bin is very wide "
            f"(from {lotarea_edges[-2]:,.0f} through the reference maximum "
            f"{lotarea_edges[-1]:,.0f}); within-bin shifts are not represented."
        )
    if not valid_2025.all():
        caveats.append(
            f"{int((~valid_2025).sum())} rows with invalid dates or dates outside 2025 "
            "were excluded."
        )

    report = {
        "analysis": "A4 feature-only population stability index comparison",
        "periods": {
            "reference": "2025-01-01 through 2025-06-30",
            "comparison": "2025-07-01 through 2025-12-31",
        },
        "source": "data/processed/labeled_sales_2025.csv",
        "selected_columns": list(CSV_COLUMNS),
        "overall_sample_counts": {
            "selected_rows": int(len(frame)),
            "valid_2025_rows": int(valid_2025.sum()),
            "reference_jan_jun": int(len(reference)),
            "comparison_jul_dec": int(len(comparison)),
        },
        "psi_method": {
            "formula": "sum((comparison_proportion - reference_proportion) * ln(comparison_proportion / reference_proportion))",
            "zero_bin_epsilon": EPSILON,
            "epsilon_application": "added to each bin count, then proportions renormalized",
        },
        "features": feature_results,
        "data_caveats": caveats,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output_path}")
    print(json.dumps({name: result["psi"] for name, result in feature_results.items()}, indent=2))


if __name__ == "__main__":
    main()
