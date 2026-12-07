# Substance

## What an expert learns

In ARQMath-3 Task 2, alternate runs pooled to depth 15 owe slightly more of their nDCG′ to the removal of unjudged formulae than their team's primary run pooled to 25 (D 0.0217, 95% interval 0.0164 to 0.0275, on 25 topics over 13 runs from 3 teams), and the judged-fraction gap sits at ranks 16 to 25 (0.3327) rather than 26 to 50 (0.0056), which fits the pool depth; the effect is small, uneven across teams (0.0006 to 0.0426) and rests on rules set after development results were seen.

## Strongest objection

The call depends on choices made after looking at development data. The decision rule and the rule that dropped XYPhoc were both set after development checks were seen (results/exposure-ledger.md). Under the rule written before those checks, the same numbers are a tie, and with XYPhoc as a fourth team D is about 0 (interval -0.0113 to 0.0106). D is also a mean of only 3 team contrasts with teams fixed, and MathDowsers contributes 0.0006, so the "supported" reading comes mostly from DPRL (0.0426) and approach0 (0.0219). A primary run is also the team's chosen configuration, so primary and alternates differ in more than pool depth; the small judged-fraction gap at ranks 26 to 50 (0.0056) argues against run choice alone, but the design cannot separate the two.

## Auditor verdict

Accept (auditor, 2026-12-02). Every evidence pointer of the 19 claims in claims.json resolves, and every display value matches its evidence or a count stated in the claim itself; the validator that shares no code with the pipeline passed 37 of 37 checks and rejected 11 of 11 planted corruptions, and the clean rerun differed in 0 compared fields. The study is not trivial: it puts a number with an interval on how much of a run's nDCG′ in one CLEF lab comes from the pool depth its run type received, and it gives per-team and per-run values that someone evaluating with condensed lists can reuse. Two limits stay attached to it. The call "supported, below the 0.05 threshold" rests on rules set after development results were seen, so it must always appear with the tie under the earlier rule and the D of about 0 with XYPhoc; FINDINGS.md and the draft email put these beside the call, and the site gives them in its own caveats section below the first screen. The mechanism check follows almost by construction from the pool design (primaries were judged to rank 25), so it shows where the effect sits rather than adding independent support.
