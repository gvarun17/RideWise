"""Load data/seed/rto_rules.toml and compute the statutory road tax for a new two-wheeler.

Only the road-tax part lives here. The full on-road calculator (fees, cess, insurance,
dealer extras) is issue #31 and builds on these functions.
"""

import tomllib
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

RULES_PATH = Path(__file__).resolve().parent.parent / "data" / "seed" / "rto_rules.toml"
Fuel = Literal["petrol", "electric"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)


class CcSlab(_Strict):
    min_cc: float = 0
    max_cc: float = float("inf")
    rate: float


class PriceSlab(_Strict):
    min_inr: int = 0
    max_inr: int = 10**12
    rate: float


class ElectricRule(_Strict):
    road_tax_exempt: bool
    registration_fee_exempt: bool
    valid_from: date
    valid_to: date


class Cess(_Strict):
    amount_inr: int
    valid_from: date


class ObservedFees(_Strict):
    petrol_typical_inr: int
    electric_typical_inr: int


class StateRules(_Strict):
    name: str
    cities: list[str]
    petrol_basis: Literal["engine_cc", "ex_showroom"]
    minimum_tax_inr: int = 0
    petrol_slabs: list[CcSlab] = []
    price_slabs: list[PriceSlab] = []
    electric: ElectricRule
    road_safety_cess: Cess | None = None
    observed_fees: ObservedFees
    sources: list[str]


class Rules(_Strict):
    states: dict[str, StateRules]

    def for_city(self, city: str) -> StateRules:
        for state in self.states.values():
            if city in state.cities:
                return state
        raise KeyError(f"no RTO rules for city {city!r}")


@lru_cache
def load_rules(path: Path = RULES_PATH) -> Rules:
    with path.open("rb") as f:
        return Rules.model_validate(tomllib.load(f))


def _round_rupee(amount: Decimal) -> int:
    return int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _rate(state: StateRules, ex_showroom_inr: int, engine_cc: float | None) -> float:
    if state.petrol_basis == "engine_cc":
        if engine_cc is None:
            raise ValueError(f"{state.name} road tax needs engine_cc")
        rates = [s.rate for s in state.petrol_slabs if s.min_cc <= engine_cc <= s.max_cc]
    else:
        rates = [s.rate for s in state.price_slabs if s.min_inr <= ex_showroom_inr <= s.max_inr]
    if len(rates) != 1:
        raise ValueError(f"{state.name}: {len(rates)} slabs match; rules file has a gap/overlap")
    return rates[0]


def road_tax_inr(
    city: str,
    fuel: Fuel,
    ex_showroom_inr: int,
    engine_cc: float | None = None,
    on_date: date | None = None,
    rules: Rules | None = None,
) -> int:
    """One-time road tax for a new, individually owned two-wheeler registered in `city`."""
    state = (rules or load_rules()).for_city(city)
    when = on_date or date.today()
    if fuel == "electric":
        ev = state.electric
        if ev.road_tax_exempt and ev.valid_from <= when <= ev.valid_to:
            return 0
        raise ValueError(
            f"{state.name} EV exemption not valid on {when}; no EV tax rule recorded yet"
        )
    tax = _round_rupee(
        Decimal(ex_showroom_inr) * Decimal(str(_rate(state, ex_showroom_inr, engine_cc)))
    )
    return max(tax, state.minimum_tax_inr)


def road_safety_cess_inr(city: str, on_date: date | None = None, rules: Rules | None = None) -> int:
    state = (rules or load_rules()).for_city(city)
    cess = state.road_safety_cess
    when = on_date or date.today()
    return cess.amount_inr if cess and when >= cess.valid_from else 0
