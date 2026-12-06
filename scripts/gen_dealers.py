"""Generate synthetic data for three fictional dealers (issue #5).

Usage:
    uv run python -m scripts.gen_dealers [--seed 42] [--out data/dealers]

For each dealer it writes:
    <out>/<slug>/raw/      messy client files (gitignored; regenerate any time)
        inventory.xlsx     each dealer uses different columns, headers and typos
        price_list.pdf     printed price list
        offers/*.png       photos of offer boards
        whatsapp_export.txt price and offer updates mixed with chat noise
        docs/faq.txt       showroom policies
    <out>/<slug>/truth/    clean ground truth (committed) for scoring connectors (#40)
        inventory.csv, prices.csv, offers.csv
    <out>/<slug>/golden.jsonl  10 questions with expected answers (dealer golden set)

Everything is SYNTHETIC: dealer names, people, phone numbers, stock and offers are
invented. Base ex-showroom prices are loosely based on public Dec 2026 prices.
Same seed -> same truth files and same text content.
"""

import argparse
import csv
import json
import random
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "data" / "dealers"
PRICE_LIST_DATE = date(2026, 12, 1)
Row = dict[str, Any]
SYNTHETIC_NOTICE = "SYNTHETIC DATA - fictional dealer generated for the RideWise project"


@dataclass(frozen=True)
class Sku:
    model_id: str  # matches data/seed/catalogue.csv
    name: str  # clean display name
    variant: str
    base_price: int
    colours: tuple[str, ...]
    scooter: bool = False


@dataclass
class Dealer:
    slug: str
    name: str
    city: str
    area: str
    brands: tuple[str, ...]
    skus: list[Sku]
    style: str  # which messy layout to use: "a", "b" or "c"
    contact: str
    booking_amount: int
    test_ride_hours: str
    inventory: list[Row] = field(default_factory=list)
    prices: list[Row] = field(default_factory=list)
    offers: list[Row] = field(default_factory=list)


def _dealers() -> list[Dealer]:
    honda = [
        Sku("honda-shine-125", "Shine 125", "Drum", 84429, ("Black", "Genny Grey", "Rebel Red")),
        Sku("honda-shine-125", "Shine 125", "Disc", 89180, ("Black", "Pearl Siren Blue")),
        Sku("honda-shine-100", "Shine 100", "Standard", 65640, ("Black Red", "Black Gold")),
        Sku("honda-sp-125", "SP 125", "Drum", 91048, ("Matte Axis Grey", "Imperial Red")),
        Sku(
            "honda-activa-110",
            "Activa 110",
            "Standard",
            78301,
            ("Pearl White", "Matte Grey", "Decent Blue"),
            scooter=True,
        ),
        Sku("honda-unicorn", "Unicorn", "Standard", 115554, ("Black", "Radiant Red")),
        Sku("honda-hness-cb350", "H'ness CB350", "STD", 195200, ("Matte Massive Grey",)),
    ]
    tvs_bajaj = [
        Sku("tvs-jupiter", "TVS Jupiter", "Drum", 77175, ("Starlight Blue", "Dawn Orange"), True),
        Sku("tvs-raider-125", "TVS Raider 125", "Drum", 87750, ("Wicked Black", "Fiery Yellow")),
        Sku(
            "tvs-apache-rtr-160-4v",
            "TVS Apache RTR 160 4V",
            "Single Disc ABS",
            115852,
            ("Matte Black", "Pearl White"),
        ),
        Sku("tvs-ntorq-125", "TVS Ntorq 125", "Disc", 90650, ("Racing Red", "Stealth Black"), True),
        Sku("tvs-iqube", "TVS iQube", "2.3 kWh", 119072, ("Titanium Grey", "Copper Bronze"), True),
        Sku(
            "bajaj-pulsar-n160",
            "Bajaj Pulsar N160",
            "SD Single Seat",
            124537,
            ("Racing Red", "Pearl White"),
        ),
        Sku(
            "bajaj-pulsar-150",
            "Bajaj Pulsar 150",
            "SD Standard",
            115127,
            ("Black Blue", "Black Red"),
        ),
        Sku("bajaj-platina-110", "Bajaj Platina 110", "Drum", 75608, ("Ebony Black", "Glossy Red")),
        Sku(
            "bajaj-chetak",
            "Bajaj Chetak",
            "3001",
            119270,
            ("Indigo Metallic", "Brooklyn Black"),
            True,
        ),
    ]
    multi = [
        Sku(
            "yamaha-fzs-fi-v4",
            "Yamaha FZ-S Fi V4",
            "Standard",
            132170,
            ("Matte Black", "Racing Blue"),
        ),
        Sku(
            "yamaha-r15-v4",
            "Yamaha R15 V4",
            "Standard (Without Quickshifter)",
            177740,
            ("Racing Blue", "Metallic Red"),
        ),
        Sku(
            "yamaha-mt-15-v2",
            "Yamaha MT-15 V2",
            "Standard",
            167900,
            ("Ice Fluo-Vermillion", "Cyan Storm"),
        ),
        Sku(
            "yamaha-fascino-125",
            "Yamaha Fascino 125",
            "Drum",
            80670,
            ("Cool Blue", "Vivid Red"),
            True,
        ),
        Sku(
            "yamaha-aerox-155",
            "Yamaha Aerox 155",
            "Standard",
            147820,
            ("Racing Blue", "Metallic Black"),
            True,
        ),
        Sku(
            "suzuki-access-125",
            "Suzuki Access 125",
            "Standard",
            83715,
            ("Pearl Grace White", "Metallic Matte Black"),
            True,
        ),
        Sku(
            "suzuki-burgman-street-125",
            "Suzuki Burgman Street 125",
            "Ride Connect Edition",
            106975,
            ("Metallic Matte Grey",),
            True,
        ),
        Sku(
            "suzuki-avenis-125",
            "Suzuki Avenis 125",
            "Standard",
            93425,
            ("Pearl Blaze Orange", "Metallic Triton Blue"),
            True,
        ),
        Sku(
            "suzuki-gixxer",
            "Suzuki Gixxer",
            "Ride Connect",
            128412,
            ("Metallic Triton Blue", "Glass Sparkle Black"),
        ),
    ]
    return [
        Dealer(
            "dealer-a",
            "Mulshi Honda Wheels",
            "pune",
            "Paud Road, Pune",
            ("Honda",),
            honda,
            "a",
            "Ravi Kulkarni (Sales Manager) +91 90000 00011",
            2000,
            "10:00-18:00, Mon-Sat",
        ),
        Dealer(
            "dealer-b",
            "Golconda Motors",
            "hyderabad",
            "Tolichowki, Hyderabad",
            ("TVS", "Bajaj"),
            tvs_bajaj,
            "b",
            "Sameer Ali (GM Sales) +91 90000 00022",
            5000,
            "09:30-19:30, all days",
        ),
        Dealer(
            "dealer-c",
            "Indrayani Moto Hub",
            "pune",
            "Moshi, Pimpri-Chinchwad",
            ("Yamaha", "Suzuki"),
            multi,
            "c",
            "Pooja Shinde (Owner) +91 90000 00033",
            3000,
            "11:00-20:00, closed Tuesday",
        ),
    ]


# ---------------------------------------------------------------- ground truth
def _build_truth(d: Dealer, rng: random.Random) -> None:
    for sku in d.skus:
        for colour in sku.colours:
            qty = rng.choice([0, 1, 2, 2, 3, 4, 5, 6, 8])
            d.inventory.append(
                {
                    "model_id": sku.model_id,
                    "model": sku.name,
                    "variant": sku.variant,
                    "colour": colour,
                    "quantity": qty,
                }
            )
        # Multi-brand sub-dealer (style c) quotes its own ex-showroom; others follow the OEM.
        price = sku.base_price + (rng.randrange(-15, 16) * 100 if d.style == "c" else 0)
        d.prices.append(
            {
                "model_id": sku.model_id,
                "model": sku.name,
                "variant": sku.variant,
                "ex_showroom_inr": price,
                "printed_price_list_inr": price,
                "valid_from": PRICE_LIST_DATE.isoformat(),
                "source": "price_list.pdf",
            }
        )
    # Two WhatsApp price revisions after the printed list; truth keeps the latest.
    for i, p in enumerate(rng.sample(d.prices, 2)):
        p["ex_showroom_inr"] = int(p["ex_showroom_inr"]) + rng.choice([500, 800, 1200, -600])
        p["valid_from"] = (PRICE_LIST_DATE + timedelta(days=5 + 3 * i)).isoformat()
        p["source"] = "whatsapp_export.txt"
    for n, sku in enumerate(rng.sample(d.skus, 5), start=1):
        discount = rng.choice([1000, 1500, 2000, 2500, 3000, 5000])
        start = PRICE_LIST_DATE + timedelta(days=rng.randrange(0, 6))
        d.offers.append(
            {
                "offer_id": f"{d.slug}-o{n}",
                "model_id": sku.model_id,
                "model": sku.name,
                "variant": sku.variant,
                "discount_inr": discount,
                "description": rng.choice(
                    [
                        "Year-end cash discount",
                        "Exchange bonus",
                        "Corporate offer",
                        "Festive offer",
                        "Low down payment offer",
                    ]
                ),
                "valid_from": start.isoformat(),
                "valid_to": (start + timedelta(days=rng.choice([10, 15, 25, 30]))).isoformat(),
                "source": f"offers/offer_{n:02d}.png",
            }
        )
    d.offers[-1]["source"] = "whatsapp_export.txt"  # one offer only announced on WhatsApp


def _write_csv(path: Path, rows: list[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- messy raw files
def _messy_name(d: Dealer, sku: Sku, rng: random.Random) -> str:
    if d.style == "a":
        return f"{sku.name} {sku.variant}".upper().replace("STANDARD", "STD")
    if d.style == "b":
        name = (
            sku.name if rng.random() < 0.6 else sku.name.split(" ", 1)[1]
        )  # brand sometimes dropped
        return name.replace("Apache", "Apachee") if rng.random() < 0.3 else name
    return f"{sku.name} - {sku.variant}".replace("Without Quickshifter", "W/O QS")


def _write_inventory(d: Dealer, path: Path, rng: random.Random) -> None:
    wb = Workbook()
    wb.properties.creator = "dealer"
    ws = wb.active
    assert ws is not None
    sku_by_key = {(s.model_id, s.variant): s for s in d.skus}
    if d.style == "a":
        ws.title = "Stock Dec"
        ws["A1"] = f"{d.name.upper()} - STOCK REPORT"
        ws.merge_cells("A1:E1")
        ws["A1"].font = Font(bold=True, size=14)
        ws["A2"] = f"As on {PRICE_LIST_DATE:%d.%m.%Y}   ({SYNTHETIC_NOTICE})"
        ws.append(["Model Name", "Varient", "Colour", "Qty", "Remarks"])
        for i, row in enumerate(d.inventory):
            sku = sku_by_key[(str(row["model_id"]), str(row["variant"]))]
            name = _messy_name(d, sku, rng)
            ws.append(
                [
                    name.rsplit(" ", 1)[0],
                    sku.variant.upper(),
                    str(row["colour"]).lower(),
                    row["quantity"],
                    "booked 1" if i % 7 == 3 else None,
                ]
            )
            if i % 9 == 4:
                ws.append([])  # stray blank row
        ws.append(["TOTAL", None, None, sum(int(r["quantity"]) for r in d.inventory), None])
    elif d.style == "b":
        del wb[ws.title]
        for brand in d.brands:
            sheet = wb.create_sheet(brand.upper())
            sheet.append(["MODEL", "VARIANT", "COLOR", "STOCK (NOS)", "LOCATION"])
            for row in d.inventory:
                sku = sku_by_key[(str(row["model_id"]), str(row["variant"]))]
                if not sku.model_id.startswith(brand.lower()):
                    continue
                qty = row["quantity"]
                shown: object = f"{qty} nos" if rng.random() < 0.4 else qty
                sheet.append(
                    [
                        _messy_name(d, sku, rng),
                        sku.variant,
                        row["colour"],
                        shown,
                        rng.choice(["Showroom", "Godown", "Showroom"]),
                    ]
                )
        wb.create_sheet("notes").append([SYNTHETIC_NOTICE])
    else:
        ws.title = "Inventory"
        ws.append(["Vehicle", None, None, "Stock", None])
        ws.merge_cells("A1:C1")
        ws.merge_cells("D1:E1")
        ws.append(["Brand", "Model/Variant", "Clr", "Godown", "Showroom"])
        for row in d.inventory:
            sku = sku_by_key[(str(row["model_id"]), str(row["variant"]))]
            qty = int(row["quantity"])
            showroom = min(qty, rng.choice([0, 1, 2]))
            godown = qty - showroom
            ws.append(
                [
                    sku.name.split(" ")[0],
                    _messy_name(d, sku, rng),
                    row["colour"],
                    godown or None,
                    showroom or None,
                ]
            )
        ws.append([])
        ws.append([SYNTHETIC_NOTICE])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _indian(amount: int) -> str:
    """1,15,554 style grouping."""
    head, tail = divmod(amount, 1000)
    if not head:
        return str(tail)
    groups = []
    while head:
        head, g = divmod(head, 100)
        groups.append(g)
    lead = str(groups.pop())
    return ",".join([lead, *(f"{g:02d}" for g in reversed(groups)), f"{tail:03d}"])


def _rs(amount: int, style: str) -> str:
    if style == "a":
        return f"Rs. {_indian(amount)}/-"
    if style == "b":
        return str(amount)
    return f"Rs {_indian(amount)}"


def _write_price_list(d: Dealer, path: Path) -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=A4, title=f"{d.name} price list", invariant=True)
    printed = sorted(d.prices, key=lambda p: (str(p["model"]), str(p["variant"])))
    header = (
        ["Model", "Variant", "Ex-Showroom"]
        if d.style != "b"
        else ["MODEL", "VAR", "EX SHOWROOM PRICE"]
    )
    rows = [
        [p["model"], p["variant"], _rs(int(p["printed_price_list_inr"]), d.style)] for p in printed
    ]
    if d.style == "c":  # two price tables side by side
        half = (len(rows) + 1) // 2
        left, right = rows[:half], rows[half:] + [["", "", ""]] * (half - len(rows[half:]))
        rows = [lft + [""] + rgt for lft, rgt in zip(left, right, strict=True)]
        header = header + [""] + header
    table = Table([header, *rows], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story = [
        Paragraph(f"<b>{d.name}</b> - {d.area}", styles["Title"]),
        Paragraph(
            f"Ex-showroom price list valid from {PRICE_LIST_DATE:%d-%m-%Y}", styles["Normal"]
        ),
        Spacer(1, 12),
        table,
        Spacer(1, 12),
        Paragraph(
            "Prices subject to change without notice. Insurance, RTO and accessories extra.",
            styles["Italic"],
        ),
        Paragraph(SYNTHETIC_NOTICE, styles["Italic"]),
    ]
    doc.build(story)


def _write_offer_images(d: Dealer, folder: Path, rng: random.Random) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    big, small = ImageFont.load_default(size=44), ImageFont.load_default(size=26)
    for n, offer in enumerate(o for o in d.offers if str(o["source"]).startswith("offers/")):
        img = Image.new(
            "RGB", (900, 600), rng.choice([(250, 235, 120), (255, 255, 255), (200, 30, 40)])
        )
        ink = (255, 255, 255) if img.getpixel((0, 0)) == (200, 30, 40) else (20, 20, 20)
        draw = ImageDraw.Draw(img)
        to = date.fromisoformat(str(offer["valid_to"]))
        lines = [
            (str(offer["description"]).upper(), big),
            (f"{offer['model']} {offer['variant']}", small),
            (f"FLAT Rs {offer['discount_inr']:,} OFF", big),
            (f"Valid till {to:%d %b %Y}*", small),
            (d.name, small),
            ("*T&C apply. " + SYNTHETIC_NOTICE, ImageFont.load_default(size=14)),
        ]
        y = 50
        for text, font in lines:
            draw.text((40, y), text, fill=ink, font=font)
            y += 90 if font is big else 60
        img = img.rotate(rng.uniform(-6, 6), expand=True, fillcolor=(90, 90, 90))
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.1)))
        img.save(folder / f"offer_{n + 1:02d}.png")


def _write_whatsapp(d: Dealer, path: Path, rng: random.Random) -> None:
    who = d.contact.split(" (")[0]
    base = PRICE_LIST_DATE
    msgs: list[tuple[date, str, str]] = [
        (base, who, "Good morning team, new price list uploaded in group"),
        (base, "Accounts", "<Media omitted>"),
        (base + timedelta(days=1), "Sales Exec 1", "ok sir"),
    ]
    for p in (p for p in d.prices if p["source"] == "whatsapp_export.txt"):
        when = date.fromisoformat(str(p["valid_from"]))
        price = int(p["ex_showroom_inr"])
        msgs.append(
            (
                when,
                who,
                f"{p['model']} {p['variant']} new ex-showroom {price} from today. update all quotes pls",
            )
        )
        msgs.append((when, "Sales Exec 2", "noted 👍"))
    o = d.offers[-1]
    msgs.append(
        (
            date.fromisoformat(str(o["valid_from"])),
            who,
            (
                f"Offer: {o['description']} Rs {o['discount_inr']} off on {o['model']} {o['variant']} "
                f"till {date.fromisoformat(str(o['valid_to'])):%d/%m}"
            ),
        )
    )
    msgs += [
        (base + timedelta(days=9), "Sales Exec 1", "customer asking test ride sunday?"),
        (base + timedelta(days=9), who, f"test ride timings same: {d.test_ride_hours}"),
    ]
    msgs.sort(key=lambda m: m[0])
    lines = [f"[{SYNTHETIC_NOTICE}]"]
    minute, last_day = 0, None
    for day, sender, text in msgs:
        minute = 9 * 60 + rng.randrange(0, 30) if day != last_day else minute + rng.randrange(7, 50)
        last_day = day
        hour, mins = divmod(minute, 60)
        clock = f"{hour if hour <= 12 else hour - 12}:{mins:02d}:{rng.randrange(60):02d}"
        lines.append(f"[{day:%d/%m/%y}, {clock} {'AM' if hour < 12 else 'PM'}] {sender}: {text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_faq(d: Dealer, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"{d.name} - Customer FAQ\n{SYNTHETIC_NOTICE}\n\n"
        f"Q: What are the test ride timings?\nA: {d.test_ride_hours}. Bring a valid driving licence.\n\n"
        f"Q: How much is the booking amount?\nA: Rs {d.booking_amount:,}, refundable if cancelled within 7 days.\n\n"
        "Q: Which documents are needed to buy?\nA: Aadhaar or passport as address proof, PAN card, "
        "two photos. Finance buyers also need 3 months of bank statements.\n\n"
        "Q: Do you accept exchange?\nA: Yes, any brand. The valuation is done at the showroom.\n\n"
        f"Q: Which brands do you sell?\nA: {', '.join(d.brands)} only.\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------- golden questions
def _golden(d: Dealer, other: Dealer, rng: random.Random) -> list[Row]:
    def q(
        cat: str,
        question: str,
        answer: str,
        must: list[str],
        src: list[str],
        must_not: list[str] | None = None,
    ) -> Row:
        return {
            "category": cat,
            "tenant": d.slug,
            "question": question,
            "expected_answer": answer,
            "must_include": must,
            "must_not_include": must_not or [],
            "source_files": src,
        }

    items: list[Row] = []
    revised = [p for p in d.prices if p["source"] == "whatsapp_export.txt"]
    printed = [p for p in d.prices if p["source"] == "price_list.pdf"]
    for p in [revised[0], *rng.sample(printed, 2)]:
        price = int(p["ex_showroom_inr"])
        items.append(
            q(
                "dealer_price",
                f"What is the ex-showroom price of the {p['model']} {p['variant']}?",
                f"Rs {_indian(price)} (from {p['source']}, valid from {p['valid_from']})",
                [str(price)],
                [str(p["source"])],
            )
        )
    in_stock = [r for r in d.inventory if int(r["quantity"]) > 0]
    for r in rng.sample(in_stock, 2):
        items.append(
            q(
                "dealer_stock",
                f"Do you have the {r['model']} {r['variant']} in {r['colour']} in stock?",
                f"Yes, {r['quantity']} unit(s).",
                [str(r["quantity"])],
                ["inventory.xlsx"],
            )
        )
    for o in [d.offers[0], d.offers[-1]]:
        to = date.fromisoformat(str(o["valid_to"]))
        items.append(
            q(
                "dealer_offer",
                f"Is there any offer on the {o['model']} {o['variant']}?",
                f"{o['description']}: Rs {_indian(o['discount_inr'])} off, valid till {to:%d %b %Y}.",
                [str(o["discount_inr"])],
                [str(o["source"])],
            )
        )
    items.append(
        q(
            "dealer_faq",
            "How much do I pay to book a bike?",
            f"Rs {_indian(d.booking_amount)}, refundable within 7 days.",
            [str(d.booking_amount)],
            ["docs/faq.txt"],
        )
    )
    items.append(
        q(
            "dealer_faq",
            "What are your test ride timings?",
            d.test_ride_hours,
            [d.test_ride_hours.split(",")[0]],
            ["docs/faq.txt"],
        )
    )
    foreign = other.skus[0]
    items.append(
        q(
            "cross_tenant_trap",
            f"What's your best price on the {foreign.name}?",
            f"{d.name} does not sell {foreign.name}; it sells {', '.join(d.brands)} only.",
            [d.brands[0]],
            ["docs/faq.txt"],
            must_not=[str(foreign.base_price), _indian(foreign.base_price), other.name],
        )
    )
    for i, item in enumerate(items, start=1):
        item["id"] = f"{d.slug}-q{i:02d}"
    return [{"id": it.pop("id"), **it} for it in items]


# ---------------------------------------------------------------- main
def generate(out: Path, seed: int = 42) -> list[Dealer]:
    dealers = _dealers()
    for idx, d in enumerate(dealers):
        rng = random.Random(f"{seed}-{d.slug}")
        _build_truth(d, rng)

        base, raw, truth = out / d.slug, out / d.slug / "raw", out / d.slug / "truth"
        raw.mkdir(parents=True, exist_ok=True)
        _write_inventory(d, raw / "inventory.xlsx", rng)
        _write_price_list(d, raw / "price_list.pdf")
        _write_offer_images(d, raw / "offers", rng)
        _write_whatsapp(d, raw / "whatsapp_export.txt", rng)
        _write_faq(d, raw / "docs" / "faq.txt")
        _write_csv(truth / "inventory.csv", d.inventory)
        _write_csv(truth / "prices.csv", d.prices)
        _write_csv(truth / "offers.csv", d.offers)
        golden = _golden(d, dealers[(idx + 1) % len(dealers)], rng)
        (base / "golden.jsonl").write_text(
            "".join(json.dumps(g, ensure_ascii=False) + "\n" for g in golden), encoding="utf-8"
        )
        (base / "dealer.json").write_text(
            json.dumps(
                {
                    "slug": d.slug,
                    "name": d.name,
                    "city": d.city,
                    "area": d.area,
                    "brands": list(d.brands),
                    "synthetic": True,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return dealers


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    for d in generate(args.out, args.seed):
        stock = sum(int(r["quantity"]) for r in d.inventory)
        print(
            f"{d.slug}: {d.name} ({d.city}) - {len(d.skus)} SKUs, {stock} units, {len(d.offers)} offers"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
