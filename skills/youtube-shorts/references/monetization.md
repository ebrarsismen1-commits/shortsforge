# Monetization and platform policy

This file summarizes policies relevant to faceless, AI-assisted Shorts.
Policies change; the agent must tell the user to confirm the current text on
YouTube's help pages before publishing. Last reviewed: 2026-12-06.

## Inauthentic (mass-produced or repetitive) content

YouTube Partner Program policy treats content that is mass-produced,
repetitive, or made from a template with little variation as ineligible for
monetization. In July 2025 YouTube renamed its "repetitious content" policy to
"inauthentic content" to make this explicit.
Source: https://support.google.com/youtube/answer/1311392

What this means for ShortsForge packages:
- Each Short needs its own research, angle, script, and visual plan. Never
  batch-generate near-identical scripts with swapped nouns.
- The narration should carry real explanation or commentary, not a list of
  facts read over stock footage.
- Record the angle in `brief.angle` and the human contribution in
  `compliance.human_input`.

## Altered or synthetic content disclosure

YouTube asks creators to disclose content that is meaningfully altered or
synthetically generated and looks realistic, through the AI-use question in
YouTube Studio at upload. Clearly unrealistic or animated content and minor
edits such as color correction do not need it.
Source: https://support.google.com/youtube/answer/14328491

Set `compliance.synthetic_disclosure` to:
- `required` when any scene shows a realistic AI-generated person, a realistic
  depiction of a real place or event that did not happen that way, or an
  AI voice that sounds like a real person.
- `not_required` when visuals are stock or archival footage, motion graphics,
  or clearly stylized illustration (`illustration` scenes), and the voice is the creator's own or a
  generic synthetic voice not imitating anyone.
- `review` when unsure. Explain in `disclosure_reason`.

An AI voiceover that does not imitate a real person and photorealistic
generated B-roll of generic scenes is a common gray zone; default to `review`
and let the human decide.

## Finance, health, and legal topics

- Add this disclaimer to the description of finance Shorts:
  "For education and entertainment only. Not financial advice."
- Never recommend buying, selling, or holding a specific security.
- Never imply guaranteed returns or "secrets the rich hide from you".
- For health or legal topics, add an equivalent disclaimer and prefer
  institutional sources.

## Things the package must never do

- Promise views, subscribers, revenue, or RPM figures.
- Claim a video "will go viral".
- Suggest buying views, engagement, or using engagement-bait comments.
