# Research and fact verification

A Short is 40 seconds long and gets watched by strangers who will screenshot
any number that looks wrong. Research is the step that protects the channel.

## Source ladder

Prefer sources higher on the list. Use at least one source from tiers 1-2 for
every number that appears on screen.

| Tier | Source type | Examples | `reliability` |
| --- | --- | --- | --- |
| 1 | Primary documents | SEC filings, company earnings releases, court records, government statistics, peer-reviewed papers, official sites of the subject | `high` |
| 2 | Institutional explainers | National labs, universities, museums, central banks, standards bodies | `high` |
| 3 | Established journalism | Major newspapers and wire services with corrections policies | `medium` |
| 4 | Reference works | Encyclopedias, well-maintained wikis (use to find tier 1-2 sources, not as the final citation) | `medium` |
| 5 | Everything else | Blogs, forums, social posts, other YouTube videos, AI answers | `low`, never sole support |

## Procedure

1. **Frame the question.** Write the one question the Short answers ("How
   does Costco actually make its profit?"). Everything else is cut.
2. **Search wide, then narrow.** Find 4-8 candidate sources, keep the 2-5 best. A
   single primary source is enough when it states every figure you use.
   Record each in `research.sources` with `id` (`S1`, `S2`...), title,
   publisher, URL, access date (`YYYY-MM-DD`), type, and reliability.
3. **Extract claims.** Each claim is one checkable sentence with its source
   ids. Copy figures exactly as the source states them, including units,
   currency, period, and fiscal-year end.
4. **Assign status.**
   - `verified`: you read this exact fact on a cited page in this session.
   - `derived`: arithmetic on verified claims (ratios, differences, unit
     conversions). Put the formula in `note`, e.g. `4,828 / 7,367 = 0.655`.
   - `needs_review`: anything you could not open, could not find stated
     directly, found only in low-reliability sources, or remember but did not
     re-read. These cannot be used in hooks or scenes.
5. **Cross-check the big number.** The figure in the hook should appear in a
   tier 1 source, or in two independent tier 2-3 sources.
6. **Check freshness.** Note the period ("fiscal 2024") in the narration or on
   screen when a figure can change. Prefer the latest full period over
   partial quarters.

## Wording that stays accurate

- Compare like with like. Membership fees are revenue and net income is
  profit, so say "fees equal about two-thirds of net income", not "two-thirds
  of profit comes from fees".
- Round only in narration, never in claims: claim "$4,828 million", narrate
  "about four point eight billion dollars".
- Attribute contested history ("according to the tower's operator...").
- Avoid superlatives ("the biggest", "the first") unless a source says so.

## When you cannot browse

Say so to the user in the first line of your answer. Still produce the
package, but mark every claim `needs_review`, set `factual_confidence` to 4
or lower, and the verdict will be `revise` by rule. List the exact facts a
human should check.

## Red flags

Drop or downgrade a claim when it shows any of these:
- Round numbers with no period ("Costco makes $5 billion from memberships").
- A statistic that appears in many listicles but no primary source.
- Quotes attributed to famous people without a dated, sourced original.
- Figures in an AI answer or a video description.
