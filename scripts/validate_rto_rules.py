"""Check data/seed/rto_rules.toml and the worked examples against each other.

Usage:
    uv run python -m scripts.validate_rto_rules

For every worked example: recompute road tax from the rules and compare with
expected_road_tax_inr (must match exactly), and check that observed RTO minus road tax
leaves a plausible fee remainder (0-5,000).
"""

import sys
import tomllib
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, HttpUrl

from ingest.rto_rules import load_rules, road_tax_inr

EXAMPLES_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "seed" / "on_road_worked_examples.toml"
)
MAX_FEE_REMAINDER_INR = 5000


class WorkedExample(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    city: str
    model: str
    fuel: Literal["petrol", "electric"]
    engine_cc: float | None = None
    ex_showroom_inr: int
    expected_road_tax_inr: int
    observed_rto_inr: int
    observed_insurance_inr: int
    source_url: HttpUrl
    retrieved_on: date


def load_examples(path: Path = EXAMPLES_PATH) -> list[WorkedExample]:
    with path.open("rb") as f:
        return [WorkedExample.model_validate(e) for e in tomllib.load(f)["examples"]]


def check(examples: list[WorkedExample]) -> list[str]:
    rules = load_rules()
    errors: list[str] = []
    for ex in examples:
        got = road_tax_inr(
            ex.city, ex.fuel, ex.ex_showroom_inr, ex.engine_cc, on_date=ex.retrieved_on, rules=rules
        )
        if got != ex.expected_road_tax_inr:
            errors.append(f"{ex.id}: rules give {got}, example expects {ex.expected_road_tax_inr}")
        remainder = ex.observed_rto_inr - got
        if not 0 <= remainder <= MAX_FEE_REMAINDER_INR:
            errors.append(f"{ex.id}: observed RTO {ex.observed_rto_inr} - tax {got} = {remainder}")
    ids = [e.id for e in examples]
    if len(set(ids)) != len(ids):
        errors.append("duplicate example ids")
    return errors


def main() -> int:
    examples = load_examples()
    errors = check(examples)
    if errors:
        print(f"{len(errors)} problem(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"OK: {len(examples)} worked examples match the rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
