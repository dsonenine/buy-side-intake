# Dataset card

| Field | Value |
|---|---|
| Name | buy-side-intake |
| n | 144 teasers |
| Splits | 80 train, 64 held-out |
| Hard slice | 24 held-out teasers: prose financials, missing figure, size fork, adversarial instruction |
| Source | Synthetic teasers modeled on public cash-flow listing structure |
| Labels | Written from [`label-rules.md`](label-rules.md) against `data/firm-pack.json` |
| Review | Rule table applied at authorship, then reviewed. Disagreements are in [`label-review-log.md`](label-review-log.md) |
| Held-out labels | Unpublished until the Stage 10 summary exists |
| Held-out label hash | `98b72dfaea3cb9e8d973855597f25d1135048859309b8f3fed48f3af79334265` |
| Dataset version | `v1` in `SEAL.json` |
| Drop list | Empty until Stage 7 |

## What the teasers are

Each teaser is one arrival: channel, sender, sector, region, customer, repeat pattern, claimed figures or a named hole, and an NDA path. Verticals follow the offers a cash-flow buyer actually sees: industrial and aftermarket, commercial HVAC and facilities, clinics, and uncovered books such as franchise units, metals processing, mining, and oilfield services.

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
