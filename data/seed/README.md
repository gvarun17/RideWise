# Seed data

Small, hand-checked data committed to Git. Raw documents (brochures, manuals) are **not** here; they go through DVC (see issue #06).

## `catalogue.csv`: 40 models, 8 brands

One row per model, base variant. Columns follow `ModelRow` in [`ingest/schemas.py`](../../ingest/schemas.py).

- Empty cell = the source did not state it. Nothing is filled from memory.
- `arai_mileage_kmpl` is the certified/claimed figure where the source labels it so; `owner_mileage_kmpl` is the owner-reported average. Many models only have the owner figure.
- `braking`: `cbs` covers combined braking under any brand name (CBS, IBS, SBT, UBS).
- EV range is the source's "riding range"; the test standard is usually not stated (see `notes`).
- `notes` flags conflicts inside a source and values to re-check against the official brochure (search for `VERIFY`).

| Brand | Models |
|---|---|
| Honda | Shine 125, Shine 100, SP 125, Activa 110, Unicorn, H'ness CB350 |
| Hero | Splendor Plus, HF Deluxe, Glamour, Xtreme 125R, Xpulse 200 4V |
| TVS | Jupiter, Raider 125, Apache RTR 160 4V, Ntorq 125, iQube |
| Bajaj | Pulsar N160, Pulsar 150, Platina 110, Dominar 400, Chetak |
| Royal Enfield | Classic 350, Hunter 350, Bullet 350, Meteor 350, Himalayan 450 |
| Yamaha | FZ-S Fi V4, R15 V4, MT-15 V2, Fascino 125, Aerox 155 |
| Suzuki | Access 125, Burgman Street 125, Avenis 125, Gixxer, Gixxer SF, V-Strom SX |
| Ather | Rizta, 450X, 450S |

## `prices.csv`: 80 rows (Pune + Hyderabad)

The base variant's full on-road breakup as listed on the source page.

- `rto_inr` is the source's RTO line. Some dealers label it "RTO and other charges" (noted per row).
- `other_inr` = on-road − ex-showroom − RTO − insurance. It holds dealer extras (accessories, handling, extended warranty, TR), cess lines shown separately, and subsidies (PM E-Drive, as negatives). `notes` lists the items. The validator checks the sum.
- `retrieved_on` is the date of the page copy that was read. Some are cached copies from Sep–Oct 2026.
- Prices are indicative, change monthly and differ between dealers. Answers must show the date.

## Sources
All values come from BikeWale model pages and price-in-city pages (licence register row L100). Each row has its URL. This is a secondary source; official brochure values replace it as the corpus (#03) is processed.

## Validate
```bash
uv run python -m scripts.validate_catalogue
```
