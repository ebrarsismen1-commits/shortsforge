# Editorial score

The score is a consistent editorial checklist so packages can be compared and
improved. **It is not a prediction of views, virality, or revenue**, and must
never be presented as one. Calibrate it over time against your own YouTube
Analytics.

## Dimensions (1-10 each)

| Key | Weight | 9-10 looks like | 5 looks like |
| --- | --- | --- | --- |
| `hook_strength` | 0.20 | Subject named in first words, real surprise, obvious first frame | Generic opener, the topic is clear but not intriguing |
| `curiosity_gap` | 0.15 | The question stays open until the turn, answered cleanly | Answer given away in sentence two |
| `retention_potential` | 0.20 | Visual change every 2-4 s, no filler sentences, strong payoff | Several static stretches or a repeated idea |
| `originality` | 0.15 | Distinct angle, own structure, nothing paraphrased from popular videos | Common angle told competently |
| `visual_potential` | 0.10 | Every scene has a concrete, producible shot | Many abstract scenes that need stock filler |
| `audience_relevance` | 0.10 | Clearly for the stated audience (references, units, currency) | Generic, could be for anyone |
| `factual_confidence` | 0.10 | Every used claim verified in tier 1-2 sources | Some used claims rest on tier 3 sources only |

Each score needs a one-sentence `rationale` that points at something specific
in the package.

## Overall

`overall = sum(score x weight)`, rounded half up to one decimal (7.55 becomes 7.6).

## Verdict rules (applied in this order)

1. `reject` if `overall` < 5.0, or `factual_confidence` < 4.
2. `revise` if any used claim is `needs_review`, or any dimension is below 6,
   or `factual_confidence` < 8, or `overall` < 7.5.
3. `production_ready` otherwise.

`validate_package.py` recomputes the overall and the verdict and fails the
package if they disagree with what you wrote.

## Improvements

Always list 1-3 concrete `improvements`, even for `production_ready`
packages ("Replace scene 4 stock shot with a bar chart", not "make it better").
