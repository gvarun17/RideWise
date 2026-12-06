"""Validate data/seed/catalogue.csv and data/seed/prices.csv.

Usage:
    uv run python -m scripts.validate_catalogue [--seed-dir data/seed]

Exits 1 and prints every problem (file, line, reason) if anything is invalid.
"""

import argparse
import csv
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from pydantic import ValidationError

from ingest.schemas import City, ModelRow, PriceRow

DEFAULT_SEED_DIR = Path(__file__).resolve().parent.parent / "data" / "seed"
MIN_MODELS = 40
MIN_BRANDS = 8


def _rows(path: Path) -> Iterator[tuple[int, dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as f:
        yield from enumerate(csv.DictReader(f), start=2)  # line 1 is the header


def _fmt(err: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc'])) or 'row'}: {e['msg']}" for e in err.errors())


def validate(seed_dir: Path) -> tuple[list[ModelRow], list[PriceRow], list[str]]:
    errors: list[str] = []
    models: list[ModelRow] = []
    prices: list[PriceRow] = []

    cat_path, price_path = seed_dir / "catalogue.csv", seed_dir / "prices.csv"
    for line_no, row in _rows(cat_path):
        try:
            models.append(ModelRow.model_validate(row))
        except ValidationError as e:
            errors.append(f"{cat_path.name}:{line_no}: {_fmt(e)}")
    for line_no, row in _rows(price_path):
        try:
            prices.append(PriceRow.model_validate(row))
        except ValidationError as e:
            errors.append(f"{price_path.name}:{line_no}: {_fmt(e)}")

    ids = Counter(m.model_id for m in models)
    errors += [f"catalogue.csv: duplicate model_id {i}" for i, n in ids.items() if n > 1]

    if len(ids) < MIN_MODELS:
        errors.append(f"catalogue.csv: {len(ids)} models, need at least {MIN_MODELS}")
    brands = {m.brand for m in models}
    if len(brands) < MIN_BRANDS:
        errors.append(f"catalogue.csv: {len(brands)} brands, need at least {MIN_BRANDS}")

    seen = Counter((p.model_id, p.city) for p in prices)
    errors += [f"prices.csv: duplicate price for {k}" for k, n in seen.items() if n > 1]
    errors += [
        f"prices.csv: unknown model_id {p.model_id}" for p in prices if p.model_id not in ids
    ]
    for model_id in ids:
        for city in City:
            if (model_id, city) not in seen:
                errors.append(f"prices.csv: missing {city.value} price for {model_id}")

    return models, prices, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-dir", type=Path, default=DEFAULT_SEED_DIR)
    args = parser.parse_args(argv)

    models, prices, errors = validate(args.seed_dir)
    if errors:
        print(f"{len(errors)} problem(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    brands = len({m.brand for m in models})
    print(f"OK: {len(models)} models, {brands} brands, {len(prices)} city prices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
