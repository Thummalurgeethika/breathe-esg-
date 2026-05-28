from __future__ import annotations

import os
import io
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Literal

import orjson
import pandas as pd
from dateutil.parser import parse as parse_dt
from django.db import transaction

from ..models import AuditLog, Company, DataSource, EmissionRecord
from .audit import log_action
from .normalization import normalize_sap_fuel, normalize_travel, normalize_utility_electricity
from .schemas import SapRow, TravelRow, UtilityRow, normalize_keys
from .validation import RowValidation, validate_dataframe_with_ge, validate_row


SourceType = Literal["SAP", "UTILITY", "TRAVEL"]


SAP_ALIASES = {
    "Plant_Code": ["Plant_Code", "Werk", "Plant", "PlantCode"],
    "Fuel_Type": ["Fuel_Type", "Kraftstoffart", "FuelType"],
    "Quantity": ["Quantity", "Menge", "Qty", "Quantity_Used"],
    "Unit": ["Unit", "Einheit", "UoM"],
    "Vendor": ["Vendor", "Lieferant", "Supplier"],
    "Currency": ["Currency", "Waehrung", "Curr"],
    "Posting_Date": ["Posting_Date", "Buchungsdatum", "PostingDate", "Date"],
}

UTILITY_ALIASES = {
    "Meter_ID": ["Meter_ID", "Meter", "MeterId"],
    "Billing_Start": ["Billing_Start", "Start", "BillingStart"],
    "Billing_End": ["Billing_End", "End", "BillingEnd"],
    "kWh": ["kWh", "Consumption_kWh", "Usage_kWh", "Energy_kWh"],
    "Tariff": ["Tariff", "Plan"],
    "Cost": ["Cost", "Amount", "Total_Cost"],
}

TRAVEL_ALIASES = {
    "Employee": ["Employee", "Traveler", "Emp"],
    "Transport_Type": ["Transport_Type", "TransportType", "Mode"],
    "Flight_From": ["Flight_From", "From", "Origin", "From_Airport"],
    "Flight_To": ["Flight_To", "To", "Destination", "To_Airport"],
    "Airport_Code": ["Airport_Code", "Airport", "IATA"],
    "Distance_km": ["Distance_km", "Distance", "Km", "DistanceKM"],
    "Hotel_Nights": ["Hotel_Nights", "Nights", "HotelNights"],
    "Activity_Date": ["Activity_Date", "Date", "TravelDate"],
}


SAP_CERBERUS = {"Quantity": {"required": True}, "Unit": {"required": True}}
UTILITY_CERBERUS = {"kWh": {"required": True}, "Meter_ID": {"required": True}}
TRAVEL_CERBERUS = {"Transport_Type": {"required": True}}


def _pick_column(row: dict[str, Any], candidates: list[str]) -> Any:
    for c in candidates:
        if c in row and row[c] not in (None, ""):
            return row[c]
    return None


def _remap_row(raw: dict[str, Any], aliases: dict[str, list[str]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for canonical, candidates in aliases.items():
        out[canonical] = _pick_column(raw, candidates)
    return out


def _parse_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value
    try:
        return parse_dt(str(value), dayfirst=False).date()
    except Exception:
        return None


@dataclass
class IngestRowResult:
    record: EmissionRecord
    validation: RowValidation


@transaction.atomic
def ingest_csv(
    *,
    company: Company,
    source_type: SourceType,
    filename: str,
    uploaded_by,
    csv_bytes: bytes,
) -> dict[str, Any]:
    df = pd.read_csv(io.BytesIO(csv_bytes), dtype=str, keep_default_na=False)
    ds = DataSource.objects.create(company=company, source_type=source_type, filename=filename, uploaded_by=uploaded_by)

    ge_errors_by_idx = validate_dataframe_with_ge(df, source_type=source_type)
    results: list[IngestRowResult] = []
    utility_periods: dict[str, list[tuple[date | None, date | None, int]]] = {}

    electricity_ef = Decimal(os.getenv("ELECTRICITY_EF_KG_PER_KWH", "0.7"))
    flight_ef = Decimal(os.getenv("FLIGHT_EF_KG_PER_KM", "0.115"))
    hotel_ef = Decimal(os.getenv("HOTEL_EF_KG_PER_NIGHT", "15"))

    total_emissions: list[float] = []

    for idx, row in df.iterrows():
        raw_row = normalize_keys(row.to_dict())
        if source_type == "SAP":
            canonical = _remap_row(raw_row, SAP_ALIASES)
            parsed, validation = validate_row(
                raw_row=canonical, source_type="SAP", pydantic_model=SapRow, cerberus_schema=SAP_CERBERUS
            )
            activity_date = _parse_date(canonical.get("Posting_Date"))
            n = normalize_sap_fuel(
                fuel_type=str(canonical.get("Fuel_Type") or ""),
                quantity=canonical.get("Quantity"),
                unit=str(canonical.get("Unit") or ""),
                activity_date=activity_date,
            )
            warnings = validation.warnings + n.warnings
            errors = validation.errors + ge_errors_by_idx.get(int(idx), [])
            status = EmissionRecord.Status.PENDING if len(errors) == 0 else EmissionRecord.Status.FAILED_VALIDATION
            record = EmissionRecord.objects.create(
                company=company,
                data_source=ds,
                source_row_index=int(idx),
                source_type=source_type,
                raw_row=raw_row,
                scope=n.scope,
                activity_type=n.activity_type,
                activity_date=n.activity_date,
                facility_code=str(canonical.get("Plant_Code") or ""),
                vendor=str(canonical.get("Vendor") or ""),
                currency=str(canonical.get("Currency") or ""),
                quantity=n.quantity,
                unit=str(canonical.get("Unit") or ""),
                normalized_quantity=n.normalized_quantity,
                normalized_unit=n.normalized_unit,
                emission_factor=n.emission_factor,
                total_emission=n.total_emission,
                status=status,
                locked=False,
                is_suspicious=False,
                validation_errors=errors,
                validation_warnings=warnings,
            )

        elif source_type == "UTILITY":
            canonical = _remap_row(raw_row, UTILITY_ALIASES)
            canonical["Billing_Start"] = _parse_date(canonical.get("Billing_Start"))
            canonical["Billing_End"] = _parse_date(canonical.get("Billing_End"))
            parsed, validation = validate_row(
                raw_row=canonical, source_type="UTILITY", pydantic_model=UtilityRow, cerberus_schema=UTILITY_CERBERUS
            )
            # Use billing_end as activity_date for trending.
            activity_date = canonical.get("Billing_End") or canonical.get("Billing_Start")
            n = normalize_utility_electricity(kwh=canonical.get("kWh"), activity_date=activity_date, electricity_ef_kg_per_kwh=electricity_ef)
            warnings = validation.warnings + n.warnings
            errors = validation.errors + ge_errors_by_idx.get(int(idx), [])
            status = EmissionRecord.Status.PENDING if len(errors) == 0 else EmissionRecord.Status.FAILED_VALIDATION
            record = EmissionRecord.objects.create(
                company=company,
                data_source=ds,
                source_row_index=int(idx),
                source_type=source_type,
                raw_row=raw_row,
                scope=n.scope,
                activity_type=n.activity_type,
                activity_date=n.activity_date,
                facility_code=str(canonical.get("Meter_ID") or ""),
                vendor="",
                currency="",
                quantity=n.quantity,
                unit="kWh",
                normalized_quantity=n.normalized_quantity,
                normalized_unit=n.normalized_unit,
                emission_factor=n.emission_factor,
                total_emission=n.total_emission,
                status=status,
                locked=False,
                is_suspicious=False,
                validation_errors=errors,
                validation_warnings=warnings,
            )
            meter = str(canonical.get("Meter_ID") or "")
            if meter:
                utility_periods.setdefault(meter, []).append(
                    (canonical.get("Billing_Start"), canonical.get("Billing_End"), int(idx))
                )

        else:  # TRAVEL
            canonical = _remap_row(raw_row, TRAVEL_ALIASES)
            if canonical.get("Airport_Code") and not (canonical.get("Flight_From") or canonical.get("Flight_To")):
                # Some exports have only one airport code; preserve it as "from" for traceability.
                canonical["Flight_From"] = canonical.get("Airport_Code")
            canonical["Activity_Date"] = _parse_date(canonical.get("Activity_Date"))
            parsed, validation = validate_row(
                raw_row=canonical, source_type="TRAVEL", pydantic_model=TravelRow, cerberus_schema=TRAVEL_CERBERUS
            )
            n = normalize_travel(
                transport_type=str(canonical.get("Transport_Type") or ""),
                distance_km=canonical.get("Distance_km"),
                flight_from=str(canonical.get("Flight_From") or "") or None,
                flight_to=str(canonical.get("Flight_To") or "") or None,
                hotel_nights=canonical.get("Hotel_Nights"),
                activity_date=canonical.get("Activity_Date"),
                flight_ef_kg_per_km=flight_ef,
                hotel_ef_kg_per_night=hotel_ef,
            )
            warnings = validation.warnings + n.warnings
            errors = validation.errors + ge_errors_by_idx.get(int(idx), [])
            status = EmissionRecord.Status.PENDING if len(errors) == 0 else EmissionRecord.Status.FAILED_VALIDATION
            record = EmissionRecord.objects.create(
                company=company,
                data_source=ds,
                source_row_index=int(idx),
                source_type=source_type,
                raw_row=raw_row,
                scope=n.scope,
                activity_type=n.activity_type,
                activity_date=n.activity_date,
                facility_code="",
                vendor=str(canonical.get("Employee") or ""),
                currency="",
                quantity=n.quantity,
                unit=n.unit,
                normalized_quantity=n.normalized_quantity,
                normalized_unit=n.normalized_unit,
                emission_factor=n.emission_factor,
                total_emission=n.total_emission,
                status=status,
                locked=False,
                is_suspicious=False,
                validation_errors=errors,
                validation_warnings=warnings,
            )

        log_action(company=company, record=record, action=AuditLog.Action.CREATE, changed_by=uploaded_by)
        results.append(IngestRowResult(record=record, validation=RowValidation(errors=record.validation_errors, warnings=record.validation_warnings)))

        if record.total_emission is not None:
            total_emissions.append(float(record.total_emission))

    # Duplicate detection within the upload (simple hash-based).
    dup_keys: dict[str, list[EmissionRecord]] = {}
    for r in EmissionRecord.objects.filter(data_source=ds):
        key = orjson.dumps(
            {
                "scope": r.scope,
                "activity_type": r.activity_type,
                "activity_date": str(r.activity_date) if r.activity_date else "",
                "quantity": str(r.quantity) if r.quantity is not None else "",
                "unit": r.unit,
            }
        ).decode("utf-8")
        dup_keys.setdefault(key, []).append(r)
    for _, group in dup_keys.items():
        if len(group) > 1:
            for r in group:
                r.validation_warnings = list(r.validation_warnings) + [{"type": "DUPLICATE", "message": "Potential duplicate row in this upload."}]
                r.is_suspicious = True
                r.save(update_fields=["validation_warnings", "is_suspicious", "updated_at"])

    # Utility billing overlap detection (per meter).
    if source_type == "UTILITY":
        overlaps: set[int] = set()
        for meter, periods in utility_periods.items():
            periods_sorted = sorted(periods, key=lambda x: (x[0] or date.min, x[1] or date.min))
            prev_start, prev_end, prev_idx = None, None, None
            for start, end, row_idx in periods_sorted:
                if prev_end and start and start <= prev_end:
                    overlaps.add(row_idx)
                    if prev_idx is not None:
                        overlaps.add(prev_idx)
                if end:
                    prev_start, prev_end, prev_idx = start, end, row_idx
        if overlaps:
            for r in EmissionRecord.objects.filter(data_source=ds, source_row_index__in=list(overlaps)):
                r.is_suspicious = True
                r.validation_warnings = list(r.validation_warnings) + [
                    {"type": "BILLING_OVERLAP", "message": "Billing period overlaps with another record for this meter."}
                ]
                r.save(update_fields=["is_suspicious", "validation_warnings", "updated_at"])

    # Suspicious outlier detection (simple z-score heuristic on total emissions).
    if len(total_emissions) >= 8:
        mean = sum(total_emissions) / len(total_emissions)
        var = sum((x - mean) ** 2 for x in total_emissions) / len(total_emissions)
        std = var ** 0.5
        if std > 0:
            for r in EmissionRecord.objects.filter(data_source=ds).exclude(total_emission__isnull=True):
                z = (float(r.total_emission) - mean) / std
                if z >= 3.0:
                    r.is_suspicious = True
                    r.validation_warnings = list(r.validation_warnings) + [{"type": "OUTLIER", "message": "Emission is a statistical outlier for this upload."}]
                    r.save(update_fields=["is_suspicious", "validation_warnings", "updated_at"])

    ds.row_count = EmissionRecord.objects.filter(data_source=ds).count()
    ds.invalid_count = EmissionRecord.objects.filter(data_source=ds, status=EmissionRecord.Status.FAILED_VALIDATION).count()
    ds.valid_count = ds.row_count - ds.invalid_count
    ds.suspicious_count = EmissionRecord.objects.filter(data_source=ds, is_suspicious=True).count()
    ds.save(update_fields=["row_count", "valid_count", "invalid_count", "suspicious_count"])

    return {
        "data_source_id": str(ds.id),
        "row_count": ds.row_count,
        "valid_count": ds.valid_count,
        "invalid_count": ds.invalid_count,
        "suspicious_count": ds.suspicious_count,
    }
