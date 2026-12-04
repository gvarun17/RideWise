# User Stories

Format: *As a … I want … so that …* with acceptance criteria. Story ids map to PRD requirements.

## Buyer
**US1 (F1) Spec lookup.** As a buyer I want to ask any spec question so that I don't have to dig through brochures.
- [ ] Answer contains the exact value and unit
- [ ] At least one citation links to the source document and page

**US2 (F2) Need-based recommendation.** As a buyer I want 2–3 models that fit my need so that I can shortlist fast.
- [ ] Each model has a one-line reason tied to my stated need
- [ ] No model exceeds my stated budget

**US3 (F3) On-road price.** As a buyer I want the on-road price in my city so that I know the real cost.
- [ ] Breakdown shows ex-showroom, road tax, registration, insurance
- [ ] Uses the rules for the selected city; says which date the prices are from

**US4 (F4) Running cost.** As a buyer I want EMI and 5-year running cost so that I can compare total cost of ownership.
- [ ] Inputs (down payment, tenure, rate, km/day) are shown and editable in the follow-up
- [ ] Petrol and EV calculations use the right energy cost

**US5 (F5) Compare.** As a buyer I want a side-by-side table so that I can see trade-offs.
- [ ] Same rows for each model; every cell cited or marked "not in source"

**US6 (F6) Maintenance.** As an owner I want service interval and tyre-pressure answers from the manual.
- [ ] Answer cites the owner manual section

**US7 (F7) Clarify.** As a buyer with a vague request I want one clarifying question rather than a random list.
- [ ] At most one question before giving results

## Dealer
**US8 (F8) Dealer mode.** As a dealer I want the assistant to answer only from my stock and offers.
- [ ] Never mentions another dealer's prices or stock

**US9 (F9) Onboarding.** As a dealer I want to hand over my files and get a working assistant the same day.
- [ ] Raw folder to working chat in < 60 minutes, with a review step for low-confidence rows

**US10 (F10) Leads.** As a dealer I want test-ride leads with the buyer's consent.
- [ ] Consent text shown and stored; phone numbers never appear in logs or traces

## Developer / operator
**US11 (F11) MCP.** As a developer I want RideWise tools in my MCP client.
- [ ] Tools listed and callable from MCP Inspector or Claude Desktop

**US12 Quality gate.** As the maintainer I want PRs that lower quality to be blocked.
- [ ] CI fails when recall@10 or faithfulness drop below thresholds
