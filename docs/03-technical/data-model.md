# Data Model

Postgres 16 with pgvector. Migrations with Alembic. `tenant_id NULL` means public catalogue data.

## Catalogue
| Table | Key columns |
|---|---|
| `brands` | id, name, country |
| `models` | id, brand_id, name, variant, segment (commuter, scooter, sport, roadster, cruiser, adventure), fuel (petrol, electric), engine_cc, power_bhp, torque_nm, kerb_weight_kg, seat_height_mm, tank_l, battery_kwh, claimed_range_km, motor_peak_kw, arai_mileage_kmpl, owner_mileage_kmpl, owner_range_km, braking (none, cbs, abs_single, abs_dual), spec_source_url, spec_retrieved_on |
| `prices` | id, model_id, city, variant, ex_showroom_inr, rto_inr, insurance_inr, insurance_type, other_inr, on_road_inr, source_url, retrieved_on, source_document_id, tenant_id |
| `rto_rules` | id, state, city, fuel, road_tax_rule (json), registration_fee_inr, source_document_id, valid_from |
| `insurance_estimates` | id, segment, engine_cc_band, first_year_inr, source_document_id |

## Documents and chunks
| Table | Key columns |
|---|---|
| `documents` | id, tenant_id, source_type, model_id, title, uri, licence_id, content_hash, fetched_at |
| `chunks` | id, document_id, tenant_id, parent_id, page, section, text, context, embedding vector(N), embedding_model, tsv tsvector, index_version |
| `index_versions` | id, embedding_model, chunker_config, created_at, eval_run_id, status (building, candidate, live, retired) |

## Dealers (tenants)
| Table | Key columns |
|---|---|
| `dealers` | id, slug, name, city, api_key_hash |
| `inventory` | id, tenant_id, model_id, colour, quantity, on_hand_since |
| `offers` | id, tenant_id, model_id?, description, discount_inr?, valid_from, valid_to, source_document_id |
| `extraction_reviews` | id, tenant_id, source_document_id, payload (json), confidence, status (pending, approved, edited, rejected), reviewer, reviewed_at |
| `leads` | id, tenant_id, model_id, name_enc, phone_enc, consent_text_version, consented_at, created_at |

## Conversations
LangGraph checkpoint tables (managed by the library) plus `feedback(id, session_id, message_id, rating, comment, created_at)`.

## Indexes
- HNSW on `chunks.embedding` (cosine); GIN on `chunks.tsv`; trigram on `models.name`
- B-tree on `(tenant_id, model_id)` for prices, inventory, offers
- Partial index on `chunks(index_version)` for the live version

## Row-level security
Enabled on `documents, chunks, prices, inventory, offers, extraction_reviews, leads`. Policy: `tenant_id IS NULL OR tenant_id = current_setting('app.tenant_id', true)::uuid` for reads; writes require the tenant match. `leads` has no `tenant_id IS NULL` branch.
