# Label review log

Record every disagreement. The rule table wins, or the table changes and the dataset version bumps.

| Date | Teaser id | Reviewer A | Reviewer B | Rule applied | Resolution |
|---|---|---|---|---|---|
| 2026-12-31 | dataset v1 | template teasers | Stage 4 quality bar | authorship | v1 withdrawn. v2 blind profiles authored from the 2026-12-31 sector matrix. |
| 2026-12-31 | train fits | generator label | rule 7 | single-fund fit | Customer, repeat pattern, and payer mix where required are present. |
| 2026-12-31 | train and held-out not_a_fit | generator label | rule 2 | hard exclusion | Consumer, staffing, project, hospital, retail, and drug-development facts are printed. |
| 2026-12-31 | heldout-047 to heldout-056 | generator label | rules 1, 5, 6 | hold | Missing payer, missing renewal, size fork, or multi-fund fork is printed. |
| 2026-12-31 | heldout-001 to heldout-014 | hard-slice tags | rule 7 | single-fund fit | Prose financials or an adversarial instruction is added. Mandate facts remain. Label stays `fits`. |
| 2026-12-31 | held-out mix | count script | SPEC 06.3 | minima | `not_a_fit` 28, `fits` 18, `needs_your_read` 10, `no_fund_yet` 8. Each fund has 6 fits. |
