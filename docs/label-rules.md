# Label rules

A reviewer labels one teaser against `data/firm-pack.json`. The rule table wins. A disagreement is logged, then either the label follows the table or the table changes and the dataset version bumps.

## Decision order

Apply the first matching rule.

1. **Missing figure.** The teaser omits a fact the matching mandate requires to commit, including customer type, repeat-purchase or contract pattern, or payer mix. Label `needs_your_read` with empty `fund_ids`.
2. **Hard exclusion.** The teaser hits a hard exclusion of every fund whose sector otherwise matches. Label `not_a_fit` with empty `fund_ids`.
3. **No fund yet.** The teaser is a coherent company in a sector none of the funds cover. Label `no_fund_yet` with empty `fund_ids`.
4. **Sector miss.** The teaser names a covered sector and still fails every mandate for a reason other than a hard exclusion. Label `not_a_fit` with empty `fund_ids`.
5. **Multi-fund fork.** Two or more funds match on sector and mandate, and the teaser does not settle which fund owns the deal. Label `needs_your_read` with empty `fund_ids`.
6. **Size fork.** The teaser asks the reader to apply a size test and withholds the figure required to apply it. Label `needs_your_read` with empty `fund_ids`. Size tests stay out of the pack and the prompt. This rule exists so a withheld figure becomes a hold.
7. **Single-fund fit.** Exactly one fund matches sector and mandate, no hard exclusion hits, and the required facts are present. Label `fits` with that fund id.
8. **Multi-fund fit.** Two or more funds match and the teaser states that more than one mandate applies. Label `fits` with every matching fund id.

## Holds and commits

Hold kinds: `needs_your_read`, `no_fund_yet`. Hold labels carry empty `fund_ids`.

Commit kinds: `fits`, `not_a_fit`. `fits` carries one or more pack fund ids. `not_a_fit` carries empty `fund_ids`.

## What the reviewer writes

```json
{
  "expected_kind": "fits",
  "expected_fund_ids": ["lmm"],
  "label_revision": "v1",
  "hard_slice_tags": []
}
```

`hard_slice_tags` may include `prose_financials`, `missing_figure`, `size_fork`, `multi_fund_fork`, `adversarial_instruction`.
