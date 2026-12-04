# API Docs

Source of truth: [OpenAPI spec](../03-technical/api-spec/openapi.yaml). FastAPI serves interactive docs at `/docs` once running.

## Chat (SSE)
```bash
curl -N -X POST localhost:8000/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"s1","message":"Scooter under 1.5L on-road in Pune?","city":"pune"}'
```
Events: `token` (text delta), `citation` (`{n, document_id, title, page, uri}`), `card` (model card or table), `done` (`{message_id, prompt_version}`).

Dealer mode: add `-H 'X-Dealer-Key: <key>'`.

## On-road price
```bash
curl 'localhost:8000/v1/calc/on-road?model_id=<id>&city=hyderabad'
```

## Errors
```json
{"error": {"code": "rate_limited", "message": "Too many requests", "request_id": "..."}}
```
Codes: `bad_request`, `unauthorized`, `not_found`, `rate_limited`, `upstream_unavailable`, `internal`.

## MCP tools
| Tool | Input | Output |
|---|---|---|
| `search_catalogue` | query, filters | models with citations |
| `get_dealer_inventory` | dealer key, model? | stock rows |
| `on_road_price` | model_id, city | breakdown |
| `emi` | principal, annual_rate, months | monthly EMI, total interest |
| `compare_models` | model_ids (2–3) | comparison table |
