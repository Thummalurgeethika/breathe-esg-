from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SapRow(BaseModel):
    plant_code: str | None = Field(default=None, alias="Plant_Code")
    fuel_type: str | None = Field(default=None, alias="Fuel_Type")
    quantity: float | None = Field(default=None, alias="Quantity")
    unit: str | None = Field(default=None, alias="Unit")
    vendor: str | None = Field(default=None, alias="Vendor")
    currency: str | None = Field(default=None, alias="Currency")
    posting_date: date | None = Field(default=None, alias="Posting_Date")

    @field_validator("quantity")
    @classmethod
    def quantity_non_negative(cls, v: float | None):
        if v is None:
            return v
        if v < 0:
            raise ValueError("quantity must be non-negative")
        return v


class UtilityRow(BaseModel):
    meter_id: str | None = Field(default=None, alias="Meter_ID")
    billing_start: date | None = Field(default=None, alias="Billing_Start")
    billing_end: date | None = Field(default=None, alias="Billing_End")
    kwh: float | None = Field(default=None, alias="kWh")
    tariff: str | None = Field(default=None, alias="Tariff")
    cost: float | None = Field(default=None, alias="Cost")

    @field_validator("kwh")
    @classmethod
    def kwh_non_negative(cls, v: float | None):
        if v is None:
            return v
        if v < 0:
            raise ValueError("kwh must be non-negative")
        return v

    @field_validator("billing_end")
    @classmethod
    def billing_end_after_start(cls, v: date | None, info):
        start = info.data.get("billing_start")
        if v and start and v < start:
            raise ValueError("billing_end must be >= billing_start")
        return v


class TravelRow(BaseModel):
    employee: str | None = Field(default=None, alias="Employee")
    transport_type: str | None = Field(default=None, alias="Transport_Type")
    flight_from: str | None = Field(default=None, alias="Flight_From")
    flight_to: str | None = Field(default=None, alias="Flight_To")
    distance_km: float | None = Field(default=None, alias="Distance_km")
    hotel_nights: float | None = Field(default=None, alias="Hotel_Nights")
    activity_date: date | None = Field(default=None, alias="Activity_Date")

    @field_validator("distance_km", "hotel_nights")
    @classmethod
    def non_negative(cls, v: float | None):
        if v is None:
            return v
        if v < 0:
            raise ValueError("value must be non-negative")
        return v


def normalize_keys(d: dict[str, Any]) -> dict[str, Any]:
    return {str(k).strip(): v for k, v in d.items()}
