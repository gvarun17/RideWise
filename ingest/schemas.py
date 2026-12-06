"""Pydantic schemas for the seed catalogue (data/seed/catalogue.csv and prices.csv).

Empty CSV cells mean "not stated by the source" and load as None. Values are never
filled from memory: a missing spec stays None until a cited source provides it.
"""

from datetime import date
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator


class Segment(StrEnum):
    commuter = "commuter"
    scooter = "scooter"
    sport = "sport"
    roadster = "roadster"
    cruiser = "cruiser"
    adventure = "adventure"


class Fuel(StrEnum):
    petrol = "petrol"
    electric = "electric"


class Braking(StrEnum):
    none = "none"
    cbs = "cbs"  # combined braking; brands call it CBS, IBS, SBT or UBS
    abs_single = "abs_single"
    abs_dual = "abs_dual"


class City(StrEnum):
    pune = "pune"
    hyderabad = "hyderabad"


class InsuranceType(StrEnum):
    third_party = "third_party"
    comprehensive = "comprehensive"
    zero_dep = "zero_dep"


class _Row(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, v: object) -> object:
        return None if v == "" else v


class ModelRow(_Row):
    model_id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    brand: str
    model: str
    variant: str
    segment: Segment
    fuel: Fuel
    engine_cc: float | None = Field(default=None, gt=50, lt=2000)
    power_bhp: float | None = Field(default=None, gt=0, lt=250)
    torque_nm: float | None = Field(default=None, gt=0, lt=250)
    kerb_weight_kg: float | None = Field(default=None, gt=60, lt=400)
    seat_height_mm: int | None = Field(default=None, gt=600, lt=1000)
    tank_l: float | None = Field(default=None, gt=2, lt=40)
    battery_kwh: float | None = Field(default=None, gt=0, lt=20)
    claimed_range_km: float | None = Field(default=None, gt=0, lt=500)
    motor_peak_kw: float | None = Field(default=None, gt=0, lt=60)
    arai_mileage_kmpl: float | None = Field(default=None, gt=10, lt=120)
    owner_mileage_kmpl: float | None = Field(default=None, gt=10, lt=120)
    owner_range_km: float | None = Field(default=None, gt=0, lt=500)
    braking: Braking
    spec_source_url: HttpUrl
    spec_retrieved_on: date
    notes: str | None = None

    @model_validator(mode="after")
    def fuel_specific_fields(self) -> Self:
        if self.fuel is Fuel.petrol:
            if self.engine_cc is None:
                raise ValueError("petrol models need engine_cc (used for road-tax slabs)")
            ev_only = [
                f
                for f in ("battery_kwh", "claimed_range_km", "motor_peak_kw", "owner_range_km")
                if getattr(self, f) is not None
            ]
            if ev_only:
                raise ValueError(f"petrol model has EV-only fields set: {ev_only}")
        else:
            if self.battery_kwh is None or self.motor_peak_kw is None:
                raise ValueError("electric models need battery_kwh and motor_peak_kw")
            petrol_only = [
                f
                for f in ("engine_cc", "tank_l", "arai_mileage_kmpl", "owner_mileage_kmpl")
                if getattr(self, f) is not None
            ]
            if petrol_only:
                raise ValueError(f"electric model has petrol-only fields set: {petrol_only}")
        return self


class PriceRow(_Row):
    model_id: str
    city: City
    variant: str
    ex_showroom_inr: int = Field(gt=20_000, lt=2_000_000)
    rto_inr: int = Field(ge=0)
    insurance_inr: int = Field(gt=0)
    insurance_type: InsuranceType
    other_inr: int  # dealer charges, accessories, subsidies (can be negative)
    on_road_inr: int = Field(gt=0)
    source_url: HttpUrl
    retrieved_on: date
    notes: str | None = None

    @model_validator(mode="after")
    def breakup_adds_up(self) -> Self:
        total = self.ex_showroom_inr + self.rto_inr + self.insurance_inr + self.other_inr
        if total != self.on_road_inr:
            raise ValueError(
                f"breakup {total} != on_road_inr {self.on_road_inr} ({self.model_id}, {self.city})"
            )
        return self
