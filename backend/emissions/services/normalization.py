from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class NormalizedEmission:
    scope: str
    activity_type: str
    activity_date: date | None
    quantity: Decimal | None
    unit: str
    normalized_quantity: Decimal | None
    normalized_unit: str
    emission_factor: Decimal | None
    total_emission: Decimal | None
    is_suspicious: bool
    warnings: list[dict[str, Any]]


FUEL_EF_KG_PER_LITER: dict[str, Decimal] = {
    "DIESEL": Decimal("2.680"),
    "GASOLINE": Decimal("2.310"),
    "PETROL": Decimal("2.310"),
    "FUEL_OIL": Decimal("3.150"),
}


def _to_decimal(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def normalize_sap_fuel(*, fuel_type: str, quantity: Any, unit: str, activity_date: date | None) -> NormalizedEmission:
    q = _to_decimal(quantity)
    u = (unit or "").strip().lower()
    fuel_key = (fuel_type or "").strip().upper()

    warnings: list[dict[str, Any]] = []

    if q is None:
        return NormalizedEmission(
            scope="SCOPE_1",
            activity_type=f"Fuel combustion - {fuel_key or 'UNKNOWN'}",
            activity_date=activity_date,
            quantity=None,
            unit=unit or "",
            normalized_quantity=None,
            normalized_unit="kgCO2e",
            emission_factor=None,
            total_emission=None,
            is_suspicious=False,
            warnings=warnings,
        )

    # Normalize quantity to liters if possible.
    liters: Decimal | None = None
    if u in {"l", "liter", "litre", "liters", "litres"}:
        liters = q
    elif u in {"ml"}:
        liters = q / Decimal("1000")
    elif u in {"gal", "gallon", "gallons"}:
        liters = q * Decimal("3.78541")
        warnings.append({"type": "UNIT_CONVERTED", "message": "Converted gallons to liters."})
    else:
        # Unknown unit - carry through, but cannot compute emissions reliably.
        warnings.append({"type": "UNKNOWN_UNIT", "message": f"Unrecognized unit '{unit}' for SAP fuel quantity."})

    ef = FUEL_EF_KG_PER_LITER.get(fuel_key)
    if liters is None or ef is None:
        if ef is None:
            warnings.append({"type": "UNKNOWN_FUEL", "message": f"Missing emission factor mapping for fuel '{fuel_type}'."})
        return NormalizedEmission(
            scope="SCOPE_1",
            activity_type=f"Fuel combustion - {fuel_key or 'UNKNOWN'}",
            activity_date=activity_date,
            quantity=q,
            unit=unit or "",
            normalized_quantity=None,
            normalized_unit="kgCO2e",
            emission_factor=ef,
            total_emission=None,
            is_suspicious=False,
            warnings=warnings,
        )

    total = liters * ef
    return NormalizedEmission(
        scope="SCOPE_1",
        activity_type=f"Fuel combustion - {fuel_key}",
        activity_date=activity_date,
        quantity=q,
        unit=unit or "",
        normalized_quantity=liters,
        normalized_unit="L",
        emission_factor=ef,
        total_emission=total,
        is_suspicious=False,
        warnings=warnings,
    )


def normalize_utility_electricity(
    *, kwh: Any, activity_date: date | None, electricity_ef_kg_per_kwh: Decimal
) -> NormalizedEmission:
    q = _to_decimal(kwh)
    warnings: list[dict[str, Any]] = []
    if q is None:
        return NormalizedEmission(
            scope="SCOPE_2",
            activity_type="Purchased electricity",
            activity_date=activity_date,
            quantity=None,
            unit="kWh",
            normalized_quantity=None,
            normalized_unit="kgCO2e",
            emission_factor=electricity_ef_kg_per_kwh,
            total_emission=None,
            is_suspicious=False,
            warnings=warnings,
        )
    total = q * electricity_ef_kg_per_kwh
    return NormalizedEmission(
        scope="SCOPE_2",
        activity_type="Purchased electricity",
        activity_date=activity_date,
        quantity=q,
        unit="kWh",
        normalized_quantity=q,
        normalized_unit="kWh",
        emission_factor=electricity_ef_kg_per_kwh,
        total_emission=total,
        is_suspicious=False,
        warnings=warnings,
    )


AIRPORTS_LATLON: dict[str, tuple[float, float]] = {
    "DEL": (28.5562, 77.1000),
    "BOM": (19.0896, 72.8656),
    "BLR": (13.1986, 77.7066),
    "CCU": (22.6547, 88.4467),
    "LHR": (51.4700, -0.4543),
    "JFK": (40.6413, -73.7781),
    "SFO": (37.6213, -122.3790),
    "FRA": (50.0379, 8.5622),
}


def _haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = a
    lat2, lon2 = b
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def normalize_travel(
    *,
    transport_type: str,
    distance_km: Any | None,
    flight_from: str | None,
    flight_to: str | None,
    hotel_nights: Any | None,
    activity_date: date | None,
    flight_ef_kg_per_km: Decimal,
    hotel_ef_kg_per_night: Decimal,
) -> NormalizedEmission:
    warnings: list[dict[str, Any]] = []
    t = (transport_type or "").strip().upper()

    if t in {"FLIGHT", "AIR", "AIR_TRAVEL"}:
        d = _to_decimal(distance_km)
        if d is None and flight_from and flight_to:
            a = AIRPORTS_LATLON.get(flight_from.strip().upper())
            b = AIRPORTS_LATLON.get(flight_to.strip().upper())
            if a and b:
                d = Decimal(str(_haversine_km(a, b)))
                warnings.append({"type": "DISTANCE_DERIVED", "message": "Derived flight distance from airport codes."})
        if d is None:
            warnings.append({"type": "MISSING_DISTANCE", "message": "Missing travel distance; emissions not computed."})
            return NormalizedEmission(
                scope="SCOPE_3",
                activity_type="Business travel - flight",
                activity_date=activity_date,
                quantity=None,
                unit="km",
                normalized_quantity=None,
                normalized_unit="kgCO2e",
                emission_factor=flight_ef_kg_per_km,
                total_emission=None,
                is_suspicious=False,
                warnings=warnings,
            )
        total = d * flight_ef_kg_per_km
        return NormalizedEmission(
            scope="SCOPE_3",
            activity_type="Business travel - flight",
            activity_date=activity_date,
            quantity=d,
            unit="km",
            normalized_quantity=d,
            normalized_unit="km",
            emission_factor=flight_ef_kg_per_km,
            total_emission=total,
            is_suspicious=False,
            warnings=warnings,
        )

    if t in {"HOTEL", "LODGING"}:
        nights = _to_decimal(hotel_nights)
        if nights is None:
            warnings.append({"type": "MISSING_NIGHTS", "message": "Missing hotel nights; emissions not computed."})
            return NormalizedEmission(
                scope="SCOPE_3",
                activity_type="Business travel - hotel",
                activity_date=activity_date,
                quantity=None,
                unit="nights",
                normalized_quantity=None,
                normalized_unit="kgCO2e",
                emission_factor=hotel_ef_kg_per_night,
                total_emission=None,
                is_suspicious=False,
                warnings=warnings,
            )
        total = nights * hotel_ef_kg_per_night
        return NormalizedEmission(
            scope="SCOPE_3",
            activity_type="Business travel - hotel",
            activity_date=activity_date,
            quantity=nights,
            unit="nights",
            normalized_quantity=nights,
            normalized_unit="nights",
            emission_factor=hotel_ef_kg_per_night,
            total_emission=total,
            is_suspicious=False,
            warnings=warnings,
        )

    warnings.append({"type": "UNKNOWN_TRANSPORT", "message": f"Unknown transport_type '{transport_type}'."})
    return NormalizedEmission(
        scope="SCOPE_3",
        activity_type=f"Business travel - {t or 'UNKNOWN'}",
        activity_date=activity_date,
        quantity=None,
        unit="",
        normalized_quantity=None,
        normalized_unit="kgCO2e",
        emission_factor=None,
        total_emission=None,
        is_suspicious=False,
        warnings=warnings,
    )

