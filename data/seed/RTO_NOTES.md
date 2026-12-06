# RTO, road tax and insurance: reference notes (Pune and Hyderabad)

Plain-language notes behind [`rto_rules.toml`](rto_rules.toml). Checked 2026-12-06. Rules change; every rule carries its source and validity dates.

## What makes up an on-road price
| Part | Who sets it | Where it lives |
|---|---|---|
| Ex-showroom | Manufacturer/dealer | `prices.csv` (#02) |
| Road tax (one-time, "life tax") | State | `rto_rules.toml` → `road_tax_inr()` |
| Registration, HSRP number plate, smart card, other RTO fees | State/central, collected by dealer | Not published as one figure; we use the typical remainder seen on dealer breakups |
| Road safety cess (Telangana) | State | `rto_rules.toml` |
| Insurance | Insurer (TP part fixed by IRDAI) | `rto_rules.toml` (TP); dealer quotes in `prices.csv` |
| Dealer extras (accessories, handling, extended warranty, AMC, RSA) | Dealer | `prices.csv` `other_inr`; optional, show separately |
| Subsidies (PM E-Drive) | Central | `prices.csv` `other_inr` as negatives |

## Maharashtra (Pune)
- **Petrol two-wheelers, individual owner:** one-time tax on the vehicle cost by engine size: **10%** below 100 cc, **11%** for 100–299 cc, **12%** for 300 cc and above. Minimum ₹1,500. Company-owned or imported bikes pay 20% (not modelled).
- **Electric:** fully exempt from motor vehicle tax and registration fees under the Maharashtra EV Policy 2025 (1 Apr 2025 – 31 Mar 2030).
- **Fees:** Pune breakups show the RTO line = tax + about ₹1,500 (Bajaj pages: ~₹855). EV breakups show ₹270 (smart card).
- **Source quality:** I could not find the official schedule on the state transport site. The slabs agree across several insurer and finance sites, and they reconcile to the rupee with five Pune breakups (W01–W04 and others in `prices.csv`). Replace with the official notification when found (licence register G001).

## Telangana (Hyderabad)
- **Petrol two-wheelers:** life tax on the ex-showroom price by price band (G.O.Ms.No. 53, effective 14 Aug 2025): **9%** below ₹50,000, **12%** for ₹50,000–1 lakh, **15%** for ₹1–2 lakh, **18%** above ₹2 lakh. Source: the GO PDF on transport.telangana.gov.in.
- **Road safety cess:** one-time **₹2,000** on new two-wheelers from 1 Mar 2026 (Telangana MVT Amendment Act 2026). Some dealers include it in the RTO line, others list "Safety Cess" separately.
- **Electric:** 100% road tax and registration fee exemption **until 31 Dec 2026**. It expires in a few weeks; an extension has been reported as under consideration. `road_tax_inr()` raises an error for EV dates after the recorded validity, so stale rules fail loudly. Hyderabad EV breakups still show ~₹3,650 on the RTO line (not explained by the sources).
- **Boundary ambiguity:** the GO says "Rs. 50,000 to Rs. 1 Lakh" and "Rs. 1 Lakh to 2 Lakh". A price of exactly ₹1,00,000 could be in either; we use the lower slab.

## Insurance
- A new two-wheeler must have a **5-year third-party** policy, paid upfront. IRDAI 5-year TP premiums (unchanged since June 2022): up to 75 cc ₹2,901; 75–150 cc ₹3,851; 150–350 cc ₹7,365; above 350 cc ₹15,117.
- Electric TP premiums use motor kW bands. Not sourced yet; added before #31 uses them.
- Dealer pages quote comprehensive or zero-depreciation packages (₹5,985–₹29,000 across the seed models). The calculator should show the TP floor and the quoted package separately.
- **Coming change:** from 15 Dec 2026, IRDAI's four-part two-wheeler policy structure applies (circular dated 2 Nov 2026).

## Worked examples
[`on_road_worked_examples.toml`](on_road_worked_examples.toml) holds 10 real breakups (5 Pune, 5 Hyderabad) covering every slab and both EV exemptions. `uv run python -m scripts.validate_rto_rules` recomputes road tax for each example. Issue #31's calculator must reproduce them.

| Id | City | Model | Ex-showroom | Rule | Road tax | Observed RTO line |
|---|---|---|---|---|---|---|
| W01 | Pune | Splendor Plus | 79,058 | 10% (<100 cc) | 7,906 | 9,406 |
| W02 | Pune | Shine 125 | 84,429 | 11% | 9,287 | 10,787 |
| W03 | Pune | Unicorn | 1,15,554 | 11% | 12,711 | 14,211 |
| W04 | Pune | H'ness CB350 | 1,95,200 | 12% (≥300 cc) | 23,424 | 24,924 |
| W05 | Pune | Ather 450X | 1,52,257 | EV exempt | 0 | 270 |
| W06 | Hyderabad | Glamour | 84,403 | 12% | 10,128 | 11,628 |
| W07 | Hyderabad | Unicorn | 1,14,545 | 15% | 17,182 | 20,655 |
| W08 | Hyderabad | Dominar 400 | 2,13,757 | 18% | 38,476 | 39,976 |
| W09 | Hyderabad | Himalayan 450 | 3,08,029 | 18% | 55,445 | 59,975 |
| W10 | Hyderabad | Rizta | 1,22,891 | EV exempt | 0 | 3,650 |

## Not legal or financial advice
These notes support a learning project. Final on-road prices come from the dealer's quote.
