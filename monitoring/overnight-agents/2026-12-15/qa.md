# QA · 15 December 2026 (06:17 run)

Automated QA, not human review.

Worker records found: discovery.md, content.md (PR #546), research.md, engineering.md (PR #547). Production branch `claude/clever-babbage-uibieq`, deployed by `site`.

| Item | Approved | Merged | Deployed | Verified live |
|---|---|---|---|---|
| [#546](https://github.com/davidomarayt/compound/pull/546) unique Research Ireland award meta descriptions (head 67915e4) | yes | yes (b05b70b) | `site` run success | yes: 12 sampled award pages show "Award reference <id>."; sitemap lists 1,188 award pages |
| [#547](https://github.com/davidomarayt/compound/pull/547) research + engineering records (head ed3949f) | yes | yes (4b8889d) | records only, no public page | n/a |

Checks: CI test and performance success on both exact head SHAs; both clean and mergeable; funding tests re-run locally, 8 passed. #546 changes one function and one test, no ad, consent or secret changes; rollback is a revert of the squash commit.
Not verified: the full 578-page uniqueness was checked by the PR test, not by a live crawl. Held: none. Skipped: none. Research and private-company items were skipped by the workers with reasons recorded.
Open note: 15 award pages still share titles (low priority, suggested for a later run).
