# User Flows

Text descriptions of the main flows. UI is a Streamlit app in v1.

## Flow 1: Need-based recommendation (buyer)
1. Buyer types a need: "scooter under 1.5L on-road in Pune, I'm 5'3"".
2. If city, budget or use is missing, RideWise asks **one** clarifying question.
3. RideWise shows 2–3 model cards: name, on-road price (city, date), key specs, one-line reason, citations.
4. Buyer follows up: "compare the first two" → comparison table.
5. Buyer: "EMI with 30k down over 2 years" → EMI breakdown with editable assumptions.

## Flow 2: Spec or maintenance question
1. "What's the service interval on model X?"
2. Answer with value and citation to the owner manual section.
3. If not found: "The documents I have don't state this" plus the closest related fact.

## Flow 3: Dealer mode (buyer on a dealer's page)
1. Chat opens with the dealer's name; tenant is fixed by the URL or API key.
2. Answers use only that dealer's stock, prices and offers, plus public specs.
3. "Book a test ride" → consent text → name and phone → lead stored for that dealer.

## Flow 4: Dealer onboarding (operator)
1. Operator drops the dealer's raw folder into `data/dealers/<slug>/raw/`.
2. `ridewise onboard <slug>` runs connectors, vision extraction, validation.
3. Low-confidence rows appear in the review queue; operator approves or edits.
4. Indexing and a smoke eval run; a report shows coverage and failures.
5. Dealer instance is live.

## Flow 5: Developer via MCP
1. Developer adds the RideWise MCP server to their client.
2. Tools appear: `search_catalogue`, `get_dealer_inventory`, `on_road_price`, `emi`, `compare_models`.
