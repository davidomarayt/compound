# Discovery · 15 December 2026 (00:15 run)

Production branch confirmed via GitHub API: `claude/clever-babbage-uibieq` at c5d4515 (GitHub Pages workflow `site`). Runbook incl. 14 Nov efficiency gates followed; deduplicated against 8 Dec records (no overnight records 9–14 Dec; 14 Dec QA #519 found no worker outputs). No GSC/GA4 calls.

## 1. Technical SEO — measurable change (staged, PR open)

Crawled all 3,449 `<loc>` in https://compound.ie/sitemap.xml (raw HTML, 15 Dec ~00:20 UTC; +1,480 since 8 Dec, mostly /funding/ pages).
- 3,449/3,449 returned 200. 0 canonical mismatches, 0 `noindex`, 0 missing titles or descriptions, exactly one `<h1>` each.
- Defect: 578 Research Ireland award pages (/funding/projects/research-ireland/…) share a meta description with another page (same amount, body, programme, duration). Fix staged: short description now ends "Award reference <id>." (compound/site/funding.py, `ri_award_answer`), plus test `test_ri_award_meta_descriptions_are_unique`. EU project pages had 0 duplicates.
- Review-only: 15 award pages in 3 groups share a title (e.g. "Research Ireland Fellowship 2025", ids 25-fellowship-4113/4114/4119); low priority, not changed.
- Orphans (no inbound links): /stocks/tech/, /stocks/kvue/, /stocks/aes/, /solar/for-installers/, /health/looksmaxxing-science-male-attractiveness/. The 13 company-research orphans from 8 Dec are gone from the list.
- Non-sitemap link targets: /search/, /feed.xml, /finance/index.json (expected).

## 2. Content Gap — review-only
No new page proposed. Backlog carried unchanged from 8 Dec: Bill 105 enactment-watch (see content.md), credit-card-costs-ireland (still no canonical page), /tag/* space-in-slug (LOW). The six funding articles David asked for are in the funding thread, not duplicated here. No search volumes claimed.

See [content.md](content.md).
