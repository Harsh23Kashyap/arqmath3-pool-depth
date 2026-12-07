# UI spec: pool depth in ARQMath-3 formula search

Written before the markup, styles and components.

## Audience and job

A reader who knows ranked retrieval evaluation, and a professor who knows this lab. In under a minute they should learn the question (do alternate runs lean more on nDCG′'s removal of unjudged formulae than their team's primary run), the answer with its denominators, the primary-run control, and that the paper's Table 4 reproduced. The one job of the page is to let them check that answer run by run: pick a team, read each run's share and judged fractions, compare one alternate with the primary, and export the comparison as a card a bundled checker accepts.

## Direction

- Product: an independent study of ARQMath-3 Task 2 scoring, for readers who evaluate search systems.
- Character: exact, patient, ledger-like.
- World: an assessor's pool sheet. Each run's ranked list of formulae, judged down to a fixed depth, with the rest left blank.
- Moments: the judged-rank strips of the run bench, and the interval chart of D against the 0.05 threshold.
- Signature: the pool line, one ink rule drawn between rank 25 and rank 26 across every judged-rank strip, where primary-run judging stopped. It appears on the strips and nowhere else.

## Type pairing

- STIX Two Text for headings and text (installed with macOS; fallbacks Times New Roman, serif). It is the face of math publishing, which is the material this lab searches.
- Menlo for run names, rank labels and figures (fallbacks ui-monospace, monospace), with tabular figures.
- Weights 400 and 500 only. Sentence case, no tracked uppercase labels, no italic emphasis.
- Scale (rem, root 16px, ratio 1.25): 0.8125 captions, 1 body, 1.25 card titles, 1.5625 section headings, 2 page title on wide screens, 1.5625 on phones. Body line height 1.6; headings 1.2. Text columns stop at 68ch.

## Palette with contrast

Light (default), measured by `python3 -m prt contrast website/palette.json`:

| Role | Hex | On | Kind |
|---|---|---|---|
| text | #1d2125 | paper #f6f6f3, surface #ffffff | text |
| secondary text | #444a51 | paper, surface | text |
| muted text | #5a6068 | paper, surface | text |
| accent ink (pool line, D interval, selection, links) | #a82466 | paper, surface | text |
| strip outline and chart axis | #80858c | surface | ui |
| judged fill | #1d2125 | surface | ui |

Dark (prefers-color-scheme: dark): text #ebeae6, secondary #c3c2bd, muted #a5a49f on paper #161719 and surface #1f2124; accent ink #f08cb3; strip outline #7a7e84; judged fill #ebeae6.

Exact ratios are in palette.json and qa/contrast.txt. The accent is claimed in the design registry (#a82466). Surfaces stay neutral; only the pool line, the D interval, the selected run and links carry the accent.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Inside a card 16 to 24; between cards 24; between page sections 64 (48 on phones). Ledger rows share one height and one gap.

## Layout archetype

Assessment pool sheet split. First screen: left, the question, our finding, the primary-run control and one action (open the run bench); right, one saved run pair (DPRL's primary TangentCFT2ED against its alternate MathAMR) drawn as judged-rank strips with the pool line. Below: the paper half beside our half, each under a heading that names its own setting (Table 4 on 76 topics; 13 runs from 3 teams on 25 topics). Then the run bench: team list, run ledger, compare picker, step-through and export, beside the one measured chart. Then closed disclosures: methods and limits, evidence labels, what was not run, sources and licenses. Every block stacks into one column below 56rem and at 200% and 250% text.

## Signature visualisation

Judged-rank strips. For one run, ranks 16 to 25 are drawn as 10 outlined cells and ranks 26 to 50 as 25 outlined cells, and a solid fill runs across each window to a width equal to the run's judged fraction there, so 1.0000 fills the window and 0.1560 fills under a sixth of it. The pool line sits between the two windows. When a strip is narrower than 20em (small screens or enlarged text) the windows stack, each keeping its own rank labels, and the pool line becomes a horizontal rule between them. The fill is the measured fraction over 25 topics, not a per-rank record, and the caption says so. Each strip carries its numbers as text beside it and an accessible label.

The measured chart is an interval chart: D with its 95% interval for the 3 teams, D with XYPhoc as a fourth team, the three team contrasts as ticks, a zero line and the 0.05 threshold line.

## Control states

- Team list: radio buttons inside 44px labels; idle (hairline border), focus (3px ring in text color), checked (accent ink border and medium weight).
- Compare picker: a native select listing the chosen team's alternates; the result shows the primary and the chosen alternate as two cards that stack at large text.
- Step-through: Play, Pause and Reset buttons; the state line says playing, paused or done. Hidden under reduced motion, where the ledger is static.
- Export: one button; the status line names the file that was written.
- Loading: the status line with aria-busy; once loaded it stays as one small muted line. Error: an explained message and a Retry button.
- Preferences (team and compared run) are kept under the key `arqmath3-pool-prefs`; denied or corrupt storage falls back to defaults.

## Motion

No entrance animation. The step-through moves the team selection once every 2.4 s across the 3 teams and stops at the last one; it pauses when the tab is hidden. Strips redraw without animation. Buttons change background and border color over 120 ms ease-out; reduced motion removes that transition.

## Copy tone

Plain, specific, sentence case, no exclamation marks, no trailing periods on labels and buttons. Every number on the page comes from claims.json. Run names are the paper's Table 4 names. Our half never says "confirmed" or "proved"; it says "supported, below the 0.05 threshold" and keeps the caveats beside the call.

## References and the decision each informed

1. The paper, Overview of ARQMath-3 (CEUR-WS Vol-3180 paper-01, CC BY 4.0): its pooling description (primary runs to 25 visually distinct formulae, alternates to 15) placed the pool line between rank 25 and rank 26; its Table 4 supplied the run names used in the ledger.
2. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: quiet neutral chrome with one accent, one main chart drawn with care and the ledger as a smaller different kind of display, sentence case and weights 400 to 500, no glow, gradient or pill badges.
3. The owner's /ui skill: the 1.25 type scale, the 4px spacing steps, the 68ch reading measure, visible focus on every control and the rendered check at desktop and phone widths.
4. The site starter README in the toolkit: the base.css stacking classes (`.stack-grid`, `.pair-list`, `.scroll-region`) decided how the ledger and the fact lists reflow at 200% and 250% text.
