# Content · 6 December 2026 (run late, 7 Dec ~14:05 UTC)

## 3. Internal Linking — measurable change (staged, not merged)

The new guide https://compound.ie/wealth/medical-expenses-tax-relief-ireland/ (published via #429, live 200 on 7 Dec) had zero inbound internal links. Added two in-context links:

- `content/wealth/tax-credits-ireland-explained.md`: the "Health expenses" bullet in the claim-it-yourself list now ends with a pointer to the guide.
- `content/wealth/paye-tax-refunds-2025-unclaimed-november-2026.md`: "medical expenses" in the refund checklist links to the guide.

Target checked live (200). No other text changed. Tests: `tests/test_content_internal_links.py` and `tests/test_article_single_h1.py` pass (9 passed).

## 4. Content Freshness — review-only

- State Pension Jan 2027 rates (€309.30 / €298, /wealth/state-pension-ireland/): Social Welfare Bill 2026 (Bill 105) checked on https://www.oireachtas.ie/en/bills/bill/2026/105/ and api.oireachtas.ie on 7 Dec. Most recent stage Dáil Committee Stage (11 Nov; API last updated 16 Nov). Not enacted, so "proposed" wording remains correct. No change.
- ECB rate mentions (2.50% deposit facility) are in dated September/October articles that attribute the figure to a dated decision; the ECB data API refused automated access, so no current-rate check was possible tonight. Not a correction candidate. Blocked for a fresh check only.

## Status

One group PR (link in PR body). Never merged here; final QA is the 06:17 task.
