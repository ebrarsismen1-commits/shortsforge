# Hooks: the first three seconds

The hook is the first spoken sentence plus the first frame. It has one job:
make the viewer need the next sentence. Write three, pick one.

## Rules

- 6-14 spoken words, deliverable in about 3 seconds.
- Back every factual hook with claim ids. A false hook is a clickbait strike
  against the channel.
- Open on the subject. "Costco..." beats "Did you know that a company...".
- The first frame must show what the first word says.
- No "Wait for it", "You won't believe", "Watch till the end".
- Each of the three hooks uses a **different type** from the table.

## Hook types

| `type` | Pattern | Example shape |
| --- | --- | --- |
| `number` | A surprising figure, with its context | "Costco made $7.4 billion last year. Selling groceries wasn't the main reason." |
| `contrarian` | Contradicts what the viewer assumes | "Costco doesn't really want to profit from what you buy." |
| `question` | A question the viewer cannot answer yet | "Why would a store charge you just to walk in?" |
| `mystery` | An unexplained object or event | "The Eiffel Tower had an expiry date." |
| `stakes` | What it costs or saves the viewer | "Your phone's map would drift 10 km a day without Einstein." |
| `story` | Drops into a moment in time | "In 1909, the Eiffel Tower's lease was almost up." |
| `comparison` | Two things side by side that shouldn't match | "A $65 card and a $7 billion profit are the same story." |

## Picking the winner

Score each hook quickly on: clarity (understood on first listen), gap (makes
the viewer want the answer), truth (fully supported), visual (has an obvious
first frame). Pick the highest total; break ties toward the one that names the
subject earliest. Record the choice with `selected: true` and one line in
`selection_reason`.

## Retention check

Read the hook, then the second sentence. If the second sentence fully answers
the hook, you have burned the gap. Move the answer later and use sentence two
to raise the stakes instead.
