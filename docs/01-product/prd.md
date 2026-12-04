# Product Requirements (PRD)

**Status:** Draft v1 · **Owner:** Varun

## Scope of v1
- Catalogue: about 40 motorcycle and scooter models (petrol and electric) across 8 brands
- Cities: Pune and Hyderabad (on-road price rules differ by state)
- Channels: web chat (Streamlit), REST API, MCP server
- Dealers: 3 synthetic dealers onboarded as tenants

## Functional requirements
| ID | Requirement | Phase |
|---|---|---|
| F1 | Answer spec and feature questions with citations | 1 |
| F2 | Recommend 2–3 models for a stated need, with a reason per model | 3–4 |
| F3 | Compute on-road price per city (ex-showroom, road tax, registration, insurance) | 4 |
| F4 | Compute EMI and 5-year running cost (fuel or charging, service, insurance) | 4 |
| F5 | Side-by-side comparison table of 2–3 models | 4 |
| F6 | Answer maintenance questions from owner manuals (service intervals, tyre pressure) | 1–3 |
| F7 | Ask a clarifying question when the need is under-specified | 4 |
| F8 | Dealer mode: answer from that dealer's stock, prices and offers only | 5 |
| F9 | Onboard a dealer from raw files (Excel, PDF, photos, WhatsApp export) | 5 |
| F10 | Capture a test-ride lead with consent | 5 |
| F11 | Expose search, inventory and calculators as MCP tools | 4 |
| F12 | Refuse out-of-scope and unsafe requests politely | 2, 7 |

## Non-functional requirements
See [SRS](../03-technical/srs.md). Key ones: p95 chat latency ≤ 6 s (streamed first token ≤ 2 s); zero cross-tenant leakage; every price shown matches the source; cost per answer tracked.

## Success metrics
| Metric | Target (planning) | Measured in |
|---|---|---|
| Retrieval recall@10 | ≥ 0.90 | Phase 3 |
| Faithfulness (Ragas) | ≥ 0.90 | Phase 3 |
| Price accuracy vs source | 100% | Phase 4 |
| Agent tool-selection accuracy | ≥ 90% | Phase 4 |
| Dealer onboarding time | < 60 min | Phase 5 |
| Cross-tenant leakage | 0 rows | Phase 5 |
| Cost per 1,000 answers | Recorded; target set after Phase 2 | Phase 2, 7 |

## Out of scope for v1
Payments and bookings, live scraping of websites, used-bike valuation, native mobile apps, languages other than English (Hindi/Marathi/Telugu are a later stretch).
