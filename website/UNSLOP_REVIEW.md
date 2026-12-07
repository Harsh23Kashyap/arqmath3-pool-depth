# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md, applied to the built site in website/dist. Credited in THIRD_PARTY_NOTICES.md.

## Direction

- Product: an independent study of ARQMath-3 Task 2 scoring, for readers who evaluate search systems.
- Character: exact, patient, ledger-like.
- World: an assessor's pool sheet, each run's ranked list judged down to a fixed depth.
- Moments: the judged-rank strips and the interval chart of D against the 0.05 threshold.
- Signature: the pool line between rank 25 and rank 26 on every strip, in the one accent.

## Images looked at (3)

1. qa/screenshots/desktop-home.png from the first QA run, at 1440 px.
2. qa/screenshots/phone-text-250.png from the third QA run. At 41,369 px tall it shrank to an unreadable thumbnail, so the next image replaced it.
3. A crop sheet of seven elements at phone 250% and tablet 200% text (h1, saved strips, team list, a ledger row, comparison, chart, footer), built from the third run's code by private/notes/enlarged-montage.mjs and kept in private/notes/.

## Signs found and what changed

| Sign (signs.md group) | Where | Fix |
|---|---|---|
| Disclosure rows with no affordance (components: summary set to flex lost its marker) | Methods, evidence and sources | summary back to list-item, so each row shows the native open marker |
| Chart rules too faint to read as the zero and threshold lines (charts: muted grid is fine, invisible reference lines are not) | interval chart | zero and 0.05 rules drawn in the secondary text color, threshold dashed |
| Counts with no claim behind them (copy: numbers must be checkable) | team labels and ledger title showed run counts | counts removed; the ledger title names the primary run, then its alternates |
| Text crossing its box at 250% (spacing and layout) | team label "MathDowsers" ran past its border | the label text may wrap inside the label |
| Labels colliding at 250% (details) | rank labels 16 and 25 ran together under the ranks 16 to 25 window | strips narrower than 20em stack the two windows, each with its own rank labels; the pool line becomes a rule between them |
| Squeezed table column at 250% (layout) | comparison table row headers | the comparison became two cards (primary, chosen alternate) that stack |

Checked and not present: gradients, glows, gradient text, emoji, pill badges, tracked uppercase labels, weights above 500, italic emphasis, exclamation marks, hype words, looping or entrance motion, more than one accent in the chrome, a second chart.

One sign left in on purpose: the small mono status line ("Saved results loaded") stays visible. Hiding it visually made the QA squeezed-text check fail at 200% and 250% (third run), and a visible line is the safer screen-reader path.

## Checklist

- Direction written, and every pass follows it: yes.
- 4px spacing scale, equal things equal: yes (rem steps of 0.25).
- One neutral ramp, three text roles, one accent with contrast: yes; 28 of 28 declared pairs pass (qa/contrast.txt).
- No hue gradients, glows or blobs; no emoji; no icon set needed: yes.
- Type: STIX Two Text and Menlo, weights 400 and 500, sentence case: yes.
- Numbers in one format with tabular figures: run figures are 4 places in Menlo; claim sentences keep the places claims.json gives.
- Nested radii: controls 8, cards 12, bench 16: yes.
- No looping or bouncy motion, no animated layout properties: yes.
- Template check: the strips, the pool line and the run names belong to this study only.

## Verification after the last change

The strip and team-label fixes came after the third image, so they were checked by measurement, not by eye: private/notes/enlarged-measure.mjs found 0 rank-label overlaps and 0 elements crossing their card or label at phone 250% and tablet 200% (all 7 strips stacked) and at desktop 100% (no strip stacked). The fourth QA run passed 40 of 40 checks; the first three reports are in qa/history/. Not checked: a spoken screen-reader session and a usability study with people.
