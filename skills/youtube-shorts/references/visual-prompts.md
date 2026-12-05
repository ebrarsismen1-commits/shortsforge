# Image and video prompts

Each scene gets three fields under `visual`: `image_prompt` (a still frame),
`video_prompt` (how that frame moves), and `camera` (the shot move). Prompts
are written to be tool-agnostic; adapt syntax to the generator you use.

## Image prompt formula

`[subject + action], [setting], [composition], [lighting], [style], vertical 9:16`

Example:
`Close-up of a hand holding a plain membership card at a warehouse store
checkout, shelves blurred in background, centered subject with empty space at
top for text, soft overhead fluorescent light, cinematic documentary photo,
vertical 9:16`

## Video prompt formula

`[starting frame summary]; [one motion]; [duration]; [camera move]`

Example:
`Starting on the card close-up; the card tilts slightly toward camera as
light flares across its surface; 3 seconds; slow push-in`

One motion per clip. Generators handle a single, simple action much better
than a sequence.

## Rules

- **No real logos, trademarks, or brand trade dress** in generated images.
  Write "a warehouse store" not the brand name; show the brand with licensed
  footage or official press imagery only if the rights allow it.
- **No real people's faces or voices** without permission, including
  executives and celebrities. Use silhouettes, hands, crowds without faces,
  or archival material with a clear license.
- **No fake documents.** Do not generate realistic-looking filings, receipts,
  or news headlines. Use clean motion graphics for numbers instead.
- **Historical scenes:** prefer public-domain archival photos (check the
  license on the hosting archive). If you generate a reconstruction, label it
  on screen ("illustration") and flag synthetic disclosure.
- **Consistency:** reuse a short style suffix across scenes (for example
  "muted teal and amber grade, 35mm documentary look") so the Short feels like
  one piece.
- **Safe area:** keep key subjects in the center 1080x1420 region; text sits
  in the top third.

## Visual types

Set `visual.type` on every scene. The type drives the disclosure check.

| `type` | Use for | Disclosure |
| --- | --- | --- |
| `ai_image`, `ai_video` | Photorealistic generated stills or clips | Likely `review` or `required` |
| `illustration` | Clearly stylized generated or drawn art (flat vector, cartoon, painterly) | Usually `not_required` |
| `stock` | Licensed stock footage or photos | Not required |
| `archival` | Historical photos/film with a clear licence | Not required |
| `motion_graphic` | Charts, counters, kinetic text | Not required |

## Data scenes

For numbers, specify a motion graphic instead of an image prompt:
`Motion graphic: two bars on dark background, left bar labelled "Membership
fees $4.8B", right bar "Net income $7.4B", bars grow from zero, 3 seconds`.
Set `type: "motion_graphic"` on the scene's `visual`.
