"""FastAPI endpoints for the Assignment 2 and Assignment 5 projects."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Callable

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from .features import FEATURE_COLUMNS, build_features


PROJECT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_PLUTO_PATH = PROJECT_DIR / "data" / "processed" / "pluto_lots_24v2.csv"
DEFAULT_MODEL_PATH = PROJECT_DIR / "artifacts" / "selected_random_forest.joblib"
DEFAULT_METADATA_PATH = (
    PROJECT_DIR / "artifacts" / "selected_random_forest.metadata.json"
)
PLUTO_COLUMNS = (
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
DECISION_THRESHOLD = 0.5
QUEENS_SUFFIX = re.compile(r"(?:,\s*)?QUEENS\s*,?\s+NY\s+\d{5}\s*$", re.IGNORECASE)


class PredictionRequest(BaseModel):
    address: str
    sale_date: date


def _default_address_normalizer(address: str) -> str | None:
    from Project.src.import_pluto import normalize_address

    return normalize_address(address)


def create_app(
    *,
    pluto_path: Path = DEFAULT_PLUTO_PATH,
    model_path: Path = DEFAULT_MODEL_PATH,
    metadata_path: Path = DEFAULT_METADATA_PATH,
    pluto_data: pd.DataFrame | None = None,
    model: Any | None = None,
    metadata: dict[str, Any] | None = None,
    address_normalizer: Callable[[str], str | None] | None = None,
) -> FastAPI:
    """Create the API, optionally injecting data and model dependencies for tests."""
    app = FastAPI()

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> Response:
        if any(
            error.get("loc") and error["loc"][-1] == "sale_date"
            for error in exc.errors()
        ):
            return JSONResponse(
                status_code=422,
                content={
                    "detail": "sale_date must be a valid ISO date (YYYY-MM-DD)."
                },
            )
        return await request_validation_exception_handler(request, exc)

    @app.on_event("startup")
    def load_prediction_resources() -> None:
        app.state.pluto_data = (
            pluto_data.copy()
            if pluto_data is not None
            else pd.read_csv(pluto_path, dtype=str, low_memory=False)
        )
        missing_columns = set(PLUTO_COLUMNS).difference(app.state.pluto_data.columns)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"PLUTO data is missing required columns: {missing}")

        app.state.model = model if model is not None else joblib.load(model_path)
        if metadata is None:
            with metadata_path.open(encoding="utf-8") as handle:
                app.state.metadata = json.load(handle)
        else:
            app.state.metadata = dict(metadata)

        metadata_features = app.state.metadata.get("features")
        if metadata_features != list(FEATURE_COLUMNS):
            raise ValueError(
                "Model metadata features must match Project.src.features.FEATURE_COLUMNS "
                "in the same order"
            )
        app.state.address_normalizer = (
            address_normalizer or _default_address_normalizer
        )

    @app.get("/add")
    def add_numbers(x: int, y: int) -> dict[str, int]:
        return {"sum": x + y}

    @app.post("/predict")
    def predict(request: PredictionRequest) -> dict[str, Any]:
        street_address = QUEENS_SUFFIX.sub("", request.address).rstrip(" ,")
        normalized_address = app.state.address_normalizer(street_address)
        data = app.state.pluto_data
        if normalized_address is None or not str(normalized_address).strip():
            matches = data.iloc[0:0]
        else:
            matches = data.loc[data["address_key"].eq(normalized_address)]

        if matches.empty:
            raise HTTPException(
                status_code=404,
                detail=(
                    "No PLUTO lot matched the normalized address. "
                    "Check the street address and try again."
                ),
            )
        if len(matches) > 1:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Multiple PLUTO lots matched the normalized address. "
                    "Provide a more specific address supported by PLUTO."
                ),
            )

        lot = matches.iloc[0].to_dict()
        features = build_features(lot, request.sale_date)
        feature_frame = pd.DataFrame(
            [{name: features[name] for name in FEATURE_COLUMNS}],
            columns=list(FEATURE_COLUMNS),
        )

        probabilities = app.state.model.predict_proba(feature_frame)
        classes = getattr(app.state.model, "classes_", None)
        if classes is None:
            raise ValueError("Model must expose classes_ containing positive class 1")
        positive_indices = [
            index for index, value in enumerate(classes) if value == 1
        ]
        if len(positive_indices) != 1:
            raise ValueError("Model classes_ must contain exactly one positive class (1)")
        positive_index = positive_indices[0]
        probability = float(probabilities[0][positive_index])
        predicted_class = (
            "above_median"
            if probability >= DECISION_THRESHOLD
            else "at_or_below_median"
        )

        return {
            "probability_above_median": probability,
            "predicted_class": predicted_class,
            "decision_threshold": DECISION_THRESHOLD,
            "model_version": app.state.metadata["version"],
            "pluto_version": lot["pluto_version"],
            "bbl": lot["bbl"],
        }

    return app


app = create_app()
