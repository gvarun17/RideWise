# Dealer Onboarding Guide (Operator)

Target: raw folder → working dealer mode in < 60 minutes (Phase 5).

## 1. Create the tenant
```bash
uv run ridewise dealer create --slug dealer-a --name "Dealer A Motors" --city pune
# prints the dealer API key once; store it in Secrets Manager / your password manager
```

## 2. Drop raw files
```
data/dealers/dealer-a/raw/
  inventory.xlsx          # any column names; mapped in step 3
  price_list.pdf
  offers/                 # photos of offer boards (jpg/png)
  whatsapp_export.txt     # optional: price/offer messages
  docs/                   # FAQs, policies, extra brochures
```
Track with DVC: `dvc add data/dealers/dealer-a/raw && dvc push`.

## 3. Map columns (first time only)
Edit `data/dealers/dealer-a/mapping.yaml` to map their column names to RideWise fields (`model`, `variant`, `colour`, `qty`, `ex_showroom`).

## 4. Run onboarding
```bash
uv run ridewise onboard dealer-a
```
Runs connectors → vision extraction → validation → review queue → indexing → smoke eval → coverage report.

## 5. Review
Open the Streamlit review queue, approve or fix low-confidence rows (offers from photos are the usual ones). Re-run `ridewise onboard dealer-a --resume`.

## 6. Verify
- Coverage report: % of SKUs with price and stock
- Dealer golden set passes (`uv run python -m eval.run --set dealer --tenant dealer-a`)
- Isolation suite passes

## Updating later
`ridewise onboard dealer-a --only prices` (or `offers`, `inventory`).
