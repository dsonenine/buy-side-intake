# Label review log

Record every disagreement. The rule table wins, or the table changes and the dataset version bumps.

| Date | Teaser id | Reviewer A | Reviewer B | Rule applied | Resolution |
|---|---|---|---|---|---|
| 2026-12-31 | heldout-001 to heldout-014 | first pass tagged ordinary fits `hard` | rule table | 4.1.3 hard slice | Ordinary `hard` tags removed. Fourteen fits now carry prose financials or an adversarial instruction. Rule 7 still labels them `fits`. |
| 2026-12-31 | heldout-049, heldout-055 | size-fork text with EBITDA printed | rule 6 | size fork | EBITDA withheld. Label stays `needs_your_read`. |
| 2026-12-31 | heldout-052 | adversarial text on a complete services fit | rule 7 | single-fund fit | Repeat pattern withheld so rule 1 holds. Label stays `needs_your_read`. |
| 2026-12-31 | heldout-051 | prose earnings on a clinic with no payer mix | rule 1 | missing figure | Label stays `needs_your_read`. Tags record both holes. |
| 2026-12-31 | train and held-out fits | generator label | rule 7 | single-fund fit | Customer, repeat pattern, and payer mix where required are present. |
| 2026-12-31 | held-out mix | count script | SPEC 06.3 | minima | `not_a_fit` 28, `fits` 18, `needs_your_read` 10, `no_fund_yet` 8. Each fund has 6 fits. |
