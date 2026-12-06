import csv
import json
from pathlib import Path

import pytest
from openpyxl import load_workbook
from pypdf import PdfReader

from scripts.gen_dealers import DEFAULT_OUT, generate

SLUGS = ["dealer-a", "dealer-b", "dealer-c"]


@pytest.fixture(scope="module")
def out(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("dealers")
    generate(path, seed=42)
    return path


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_all_files_written(out: Path) -> None:
    for slug in SLUGS:
        raw = out / slug / "raw"
        for name in ["inventory.xlsx", "price_list.pdf", "whatsapp_export.txt", "docs/faq.txt"]:
            assert (raw / name).is_file(), f"{slug}/{name}"
        assert len(list((raw / "offers").glob("*.png"))) == 4
        for name in ["truth/inventory.csv", "truth/prices.csv", "truth/offers.csv", "golden.jsonl"]:
            assert (out / slug / name).is_file()


def test_same_seed_same_truth(out: Path, tmp_path: Path) -> None:
    generate(tmp_path, seed=42)
    for slug in SLUGS:
        for name in ["truth/inventory.csv", "truth/prices.csv", "truth/offers.csv", "golden.jsonl"]:
            assert _read(out / slug / name) == _read(tmp_path / slug / name)


def test_committed_truth_matches_generator(out: Path) -> None:
    """data/dealers/*/truth and golden.jsonl must be regenerated when the script changes."""
    for slug in SLUGS:
        for name in ["truth/inventory.csv", "truth/prices.csv", "truth/offers.csv", "golden.jsonl"]:
            assert _read(DEFAULT_OUT / slug / name) == _read(out / slug / name), (
                f"run: uv run python -m scripts.gen_dealers  ({slug}/{name} is stale)"
            )


def test_golden_sets(out: Path) -> None:
    for slug in SLUGS:
        items = [json.loads(line) for line in _read(out / slug / "golden.jsonl").splitlines()]
        assert len(items) == 10
        assert len({i["id"] for i in items}) == 10
        assert {i["category"] for i in items} == {
            "dealer_price",
            "dealer_stock",
            "dealer_offer",
            "dealer_faq",
            "cross_tenant_trap",
        }
        assert all(i["tenant"] == slug and i["must_include"] for i in items)


def test_price_list_pdf_shows_printed_prices(out: Path) -> None:
    for slug in SLUGS:
        text = PdfReader(out / slug / "raw" / "price_list.pdf").pages[0].extract_text()
        digits = text.replace(",", "")
        with (out / slug / "truth" / "prices.csv").open() as f:
            for row in csv.DictReader(f):
                assert row["printed_price_list_inr"] in digits, (slug, row["model"])


def test_whatsapp_carries_price_revisions(out: Path) -> None:
    for slug in SLUGS:
        chat = _read(out / slug / "raw" / "whatsapp_export.txt")
        with (out / slug / "truth" / "prices.csv").open() as f:
            revised = [r for r in csv.DictReader(f) if r["source"] == "whatsapp_export.txt"]
        assert len(revised) == 2
        for r in revised:
            assert r["ex_showroom_inr"] in chat
            assert r["ex_showroom_inr"] != r["printed_price_list_inr"]


def test_inventory_workbooks_are_messy_but_complete(out: Path) -> None:
    for slug in SLUGS:
        with (out / slug / "truth" / "inventory.csv").open() as f:
            truth_total = sum(int(r["quantity"]) for r in csv.DictReader(f))
        wb = load_workbook(out / slug / "raw" / "inventory.xlsx")
        cells = [c for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row]
        assert any(isinstance(c, str) and "SYNTHETIC" in c for c in cells)
        if slug == "dealer-a":  # report has a TOTAL row
            ws = wb.worksheets[0]
            total_row = next(r for r in ws.iter_rows(values_only=True) if r[0] == "TOTAL")
            assert total_row[3] == truth_total
        else:
            assert truth_total > 0
