from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import great_expectations as ge
import pandas as pd
from cerberus import Validator
from pydantic import ValidationError


SourceType = Literal["SAP", "UTILITY", "TRAVEL"]


@dataclass
class RowValidation:
    errors: list[dict[str, Any]]
    warnings: list[dict[str, Any]]

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def _cerberus_validate(row: dict[str, Any], schema: dict[str, Any]) -> list[dict[str, Any]]:
    v = Validator(schema, purge_unknown=False, allow_unknown=True)
    ok = v.validate(row)
    if ok:
        return []
    errors: list[dict[str, Any]] = []
    for field, reasons in v.errors.items():
        errors.append({"type": "CERBERUS", "field": field, "message": str(reasons)})
    return errors


def validate_dataframe_with_ge(df: pd.DataFrame, *, source_type: SourceType) -> dict[int, list[dict[str, Any]]]:
    """
    Returns a mapping of row_index -> list[error] based on GE expectations.
    Kept intentionally lightweight/in-memory for this assignment.
    """
    if df.empty:
        return {}

    gdf = ge.from_pandas(df)
    unexpected: dict[int, list[dict[str, Any]]] = {}

    required_cols = []
    if source_type == "SAP":
        required_cols = ["Fuel_Type", "Quantity", "Unit"]
    elif source_type == "UTILITY":
        required_cols = ["Meter_ID", "Billing_Start", "Billing_End", "kWh"]
    elif source_type == "TRAVEL":
        required_cols = ["Transport_Type"]

    for col in required_cols:
        if col in df.columns:
            res = gdf.expect_column_values_to_not_be_null(col, mostly=1.0, result_format="SUMMARY")
            idxs = (res.get("result") or {}).get("unexpected_index_list") or []
            for idx in idxs:
                unexpected.setdefault(int(idx), []).append({"type": "GE", "field": col, "message": "Missing value."})

    if source_type in {"SAP", "UTILITY"}:
        col = "Quantity" if source_type == "SAP" else "kWh"
        if col in df.columns:
            res = gdf.expect_column_values_to_be_between(col, min_value=0, result_format="SUMMARY")
            idxs = (res.get("result") or {}).get("unexpected_index_list") or []
            for idx in idxs:
                unexpected.setdefault(int(idx), []).append({"type": "GE", "field": col, "message": "Negative value."})

    return unexpected


def validate_row(
    *, raw_row: dict[str, Any], source_type: SourceType, pydantic_model, cerberus_schema: dict[str, Any]
) -> tuple[Any | None, RowValidation]:
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    errors.extend(_cerberus_validate(raw_row, cerberus_schema))
    parsed = None
    try:
        parsed = pydantic_model.model_validate(raw_row)
    except ValidationError as e:
        for err in e.errors():
            loc = ".".join([str(p) for p in err.get("loc", [])])
            errors.append({"type": "PYDANTIC", "field": loc, "message": err.get("msg")})

    # Soft warnings
    if source_type == "SAP":
        if not raw_row.get("Fuel_Type"):
            warnings.append({"type": "MISSING_FUEL_TYPE", "message": "Fuel_Type missing; mapping may fail."})
    if source_type == "TRAVEL":
        if raw_row.get("Transport_Type", "").strip().upper() in {"FLIGHT", "AIR"}:
            if not raw_row.get("Distance_km") and not (raw_row.get("Flight_From") and raw_row.get("Flight_To")):
                warnings.append({"type": "MISSING_DISTANCE", "message": "Flight distance not provided and cannot be derived."})

    return parsed, RowValidation(errors=errors, warnings=warnings)

