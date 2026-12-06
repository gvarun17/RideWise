from datetime import date

import pytest

from ingest.rto_rules import load_rules, road_safety_cess_inr, road_tax_inr
from scripts.validate_rto_rules import check, load_examples


def test_rules_file_loads_both_cities() -> None:
    rules = load_rules()
    assert rules.for_city("pune").name == "Maharashtra"
    assert rules.for_city("hyderabad").name == "Telangana"


def test_ten_worked_examples_match_rules() -> None:
    examples = load_examples()
    assert len(examples) == 10
    assert {e.city for e in examples} == {"pune", "hyderabad"}
    assert check(examples) == []


@pytest.mark.parametrize(
    ("cc", "rate"),
    [(97.2, 0.10), (99.999, 0.10), (100, 0.11), (299.9, 0.11), (300, 0.12), (451.65, 0.12)],
)
def test_maharashtra_cc_slabs(cc: float, rate: float) -> None:
    assert road_tax_inr("pune", "petrol", 100_000, cc, date(2026, 12, 6)) == round(100_000 * rate)


@pytest.mark.parametrize(
    ("price", "rate"),
    [
        (49_999, 0.09),
        (50_000, 0.12),
        (100_000, 0.12),
        (100_001, 0.15),
        (200_000, 0.15),
        (200_001, 0.18),
    ],
)
def test_telangana_price_slabs(price: int, rate: float) -> None:
    expected = int(price * rate + 0.5)
    assert road_tax_inr("hyderabad", "petrol", price, 125, date(2026, 12, 6)) == expected


def test_rounding_is_half_up() -> None:
    # 84,246 x 12% = 10,109.52 -> 10,110 (seen on the Hyderabad Shine 125 breakup)
    assert road_tax_inr("hyderabad", "petrol", 84_246, 123.94, date(2026, 12, 6)) == 10_110


def test_maharashtra_minimum_tax() -> None:
    assert road_tax_inr("pune", "petrol", 10_000, 97, date(2026, 12, 6)) == 1500


def test_ev_exempt_within_validity() -> None:
    assert road_tax_inr("pune", "electric", 150_000, on_date=date(2030, 3, 31)) == 0
    assert road_tax_inr("hyderabad", "electric", 150_000, on_date=date(2026, 12, 31)) == 0


def test_telangana_ev_exemption_expiry_is_explicit() -> None:
    with pytest.raises(ValueError, match="EV exemption not valid"):
        road_tax_inr("hyderabad", "electric", 150_000, on_date=date(2027, 1, 1))


def test_maharashtra_needs_engine_cc() -> None:
    with pytest.raises(ValueError, match="engine_cc"):
        road_tax_inr("pune", "petrol", 90_000, None, date(2026, 12, 6))


def test_road_safety_cess() -> None:
    assert road_safety_cess_inr("hyderabad", date(2026, 3, 1)) == 2000
    assert road_safety_cess_inr("hyderabad", date(2026, 2, 28)) == 0
    assert road_safety_cess_inr("pune", date(2026, 12, 6)) == 0


def test_unknown_city() -> None:
    with pytest.raises(KeyError):
        road_tax_inr("chennai", "petrol", 90_000, 110, date(2026, 12, 6))
