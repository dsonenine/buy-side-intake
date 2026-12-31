# Dataset card

| Field | Value |
|---|---|
| Name | buy-side-intake |
| n | 144 teasers |
| Splits | 80 train, 64 held-out |
| Hard slice | 24 held-out teasers: prose financials, missing figure, size fork, adversarial instruction |
| Source | Synthetic blind-profile teasers authored from the 2026-12-31 sector matrix |
| Labels | Written from [`label-rules.md`](label-rules.md) against `data/firm-pack.json` |
| Review | Rule table applied at authorship, then reviewed. Disagreements are in [`label-review-log.md`](label-review-log.md) |
| Held-out labels | Unpublished until the Stage 10 summary exists |
| Held-out label hash | `9b0937efd1265a6d13334cfd13339ea0b7c6023a2e22b51cc3c0d2386cbbee11` |
| Dataset version | `v2` in `SEAL.json` |
| Drop list | Empty until Stage 7 |

## What the teasers are

Each teaser is one blind arrival: project code, headline, business overview, investment highlights, customer profile, claimed financial snapshot, transaction, and NDA path. Verticals follow the offers a cash-flow buyer actually sees: industrial and aftermarket, commercial HVAC and facilities, clinics, B2B contracts, and uncovered books such as franchise units, metals processing, mining, and oilfield services.

## Split rule

Train is for baseline, SFT, and optional RL. Held-out is never used for training, prompt edits, or threshold changes. Hard is a tagged subset of held-out.

## Held-out mix minima

| Kind | Minimum |
|---|---|
| `not_a_fit` | 28 |
| `fits` | 18 |
| `needs_your_read` | 10 |
| `no_fund_yet` | 8 |

Each fund is the labeled fund on at least 3 held-out `fits` teasers.

## What this dataset does not contain

No real mail. No real firms, banks, or people. No mdate receipts. No client teaser.

## Seal

`scripts/seal_splits.py` writes SHA-256 of every public teaser, the pack, the index, and the train labels. Held-out label bytes stay out of git. `SEAL.json` stores their tree hash, printed above.
