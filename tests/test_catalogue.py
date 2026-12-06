import csv
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from ingest.schemas import ModelRow, PriceRow
from scripts.validate_catalogue import DEFAULT_SEED_DIR, main, validate


def test_seed_catalogue_is_valid() -> None:
    models, prices, errors = validate(DEFAULT_SEED_DIR)
    assert errors == []
    assert len(models) >= 40
    assert len({m.brand for m in models}) >= 8
    assert len(prices) == 2 * len(models)


def test_cli_returns_zero_on_valid_seed(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert "OK:" in capsys.readouterr().out


def _petrol_row(**overrides: str) -> dict[str, str]:
    row = {
        "model_id": "acme-zip-125",
        "brand": "Acme",
        "model": "Zip 125",
        "variant": "Drum",
        "segment": "commuter",
        "fuel": "petrol",
        "engine_cc": "124.7",
        "power_bhp": "10",
        "torque_nm": "10",
        "kerb_weight_kg": "115",
        "seat_height_mm": "790",
        "tank_l": "10",
        "battery_kwh": "",
        "claimed_range_km": "",
        "motor_peak_kw": "",
        "arai_mileage_kmpl": "",
        "owner_mileage_kmpl": "55",
        "owner_range_km": "",
        "braking": "cbs",
        "spec_source_url": "https://example.com/zip",
        "spec_retrieved_on": "2026-12-06",
        "notes": "",
    }
    row.update(overrides)
    return row


def test_empty_cells_become_none() -> None:
    m = ModelRow.model_validate(_petrol_row(torque_nm=""))
    assert m.torque_nm is None


def test_petrol_needs_engine_cc() -> None:
    with pytest.raises(ValidationError, match="engine_cc"):
        ModelRow.model_validate(_petrol_row(engine_cc=""))


def test_petrol_rejects_ev_fields() -> None:
    with pytest.raises(ValidationError, match="EV-only"):
        ModelRow.model_validate(_petrol_row(battery_kwh="3"))


def test_unknown_segment_rejected() -> None:
    with pytest.raises(ValidationError):
        ModelRow.model_validate(_petrol_row(segment="hyperbike"))


def test_price_breakup_must_add_up() -> None:
    row = {
        "model_id": "acme-zip-125",
        "city": "pune",
        "variant": "Drum",
        "ex_showroom_inr": "80000",
        "rto_inr": "10300",
        "insurance_inr": "7000",
        "insurance_type": "comprehensive",
        "other_inr": "0",
        "on_road_inr": "97300",
        "source_url": "https://example.com/zip/price",
        "retrieved_on": "2026-12-06",
        "notes": "",
    }
    assert PriceRow.model_validate(row).on_road_inr == 97300
    with pytest.raises(ValidationError, match="breakup"):
        PriceRow.model_validate({**row, "on_road_inr": "97301"})


def test_missing_city_price_is_reported(tmp_path: Path) -> None:
    for name in ("catalogue.csv", "prices.csv"):
        shutil.copy(DEFAULT_SEED_DIR / name, tmp_path / name)
    with (tmp_path / "prices.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys())
    rows = [r for r in rows if not (r["model_id"] == "honda-shine-125" and r["city"] == "pune")]
    with (tmp_path / "prices.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    _, _, errors = validate(tmp_path)
    assert errors == ["prices.csv: missing pune price for honda-shine-125"]
