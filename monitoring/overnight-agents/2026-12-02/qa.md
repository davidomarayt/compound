# Overnight editorial QA, 2 December 2026

Automated QA (the "tenth agent"). AUTOMATED QA IS NOT HUMAN REVIEW.

Run note: the scheduled 06:17 run on 2 Dec was cut off by an API error. This record was
completed on an automatic retry at 14:02 UTC on 7 Dec 2026, five days late.

## Worker outputs (2 Dec)
| Worker | Record | State |
|---|---|---|
| Discovery | discovery.md (in PR #388) | present |
| Content | content.md (in PR #388) | present |
| Research | research.md | missing, not found on production or in any PR |
| Engineering | engineering.md | missing, not found on production or in any PR |

Only one proposed PR exists for 2 Dec: [#388](https://github.com/davidomarayt/compound/pull/388).
No overnight-agents folders exist for 3 to 6 Dec on production either.

## PR #388: URL-safe tag links and deposits article inbound links
Head SHA `69a469af347cd4fffee01356faeb103212174078`, base `claude/clever-babbage-uibieq` at `1c659377`.

- Outputs: `tag_slug()` normalises tag hrefs and tag-page grouping; raw-tag paths become
  noindex redirect stubs (no 404s). Two contextual sentences linking to
  /news/irish-household-deposits-october-2026/.
- Primary sources: 0.23% (Sept 2026 overnight rate) and €178.7bn match the target article,
  which cites Central Bank Retail Interest Rates (Sept 2026) and Money and Banking Statistics (Oct 2026). Target live, 200.
- Licences: no new images or third-party text.
- Duplication: no new pages; tag pages stay noindex and out of the sitemap.
- Ads and consent: tag pages keep ads_allowed=False as before; article ad loading and consent controls untouched.
- Code safety: template filter plus build-time grouping only; no secrets or settings.
- Tests: CI `test` and `performance` succeeded on the exact head SHA. QA also merged the head into
  current production locally and ran the full suite: 504 passed.
- Conflicts: none (mergeable_state clean on 7 Dec).
- Rollback: revert the merge commit.

State: **approved by automated QA, held (not merged)**. The merge call was refused by this
environment's permission check on the late retry, so nothing was merged, deployed or verified live.
Needs David's go-ahead to merge.

| PR | Approved (automated) | Merged | Deployed | Verified live | Held | Skipped |
|---|---|---|---|---|---|---|
| #388 | yes | no | no | no | yes | no |
