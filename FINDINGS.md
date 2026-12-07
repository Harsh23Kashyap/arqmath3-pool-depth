# Findings: pool depth and the share of nDCG′ that comes from dropping unjudged formulae

Paper: Overview of ARQMath-3 (2022), CEUR-WS Vol-3180 paper-01, Table 4, Task 2 (formula search), ARQMath-3 columns. In that evaluation, primary runs were pooled to their first 25 visually distinct formulae and alternate runs to their first 15 (paper page 14), and nDCG′ removes unjudged formulae before scoring. The question, registered and sealed before the run (PROTOCOL.md, results/freeze.json): does an alternate run's nDCG′ owe more to that removal than its own team's primary run's does?

## Primary result

On the 25 evaluation topics (a seeded sample of the 57 assessed topics outside the 19-topic development slice), over 13 runs from 3 teams (approach0, DPRL, MathDowsers):

- A run's share is 1 minus (sum of nDCG0 over topics) divided by (sum of nDCG′), where nDCG0 keeps unjudged formulae in place with gain 0. D is the mean over the 3 teams of (the alternates' mean share minus the primary's share).
- D = 0.0217, 95% bootstrap interval 0.0164 to 0.0275 (10,000 topic resamples, seed 20261202, SE 0.0028).
- Call under the protocol rule: "supported, below the 0.05 threshold". The numerical target for "supported, material" (D of 0.05 or more with the interval above 0) was missed.
- 25 of 25 cohort topics are discordant (floor 10). The interval is narrower than the plus or minus 0.01 the cohort was sized for, so the result is above the precision floor.

Three caveats go with this call:

1. The decision rule and the team rule were set after development results were seen (results/exposure-ledger.md). The development slice had given D 0.0273, interval 0.0192 to 0.0367, on 19 topics.
2. Under the rule written before development checks 2 and 3 (tie when the interval lies inside plus or minus 0.03), the same numbers are a tie.
3. With XYPhoc added as a fourth team, D rounds to -0.0 at 4 places (interval -0.0113 to 0.0106), and XYPhoc's own contrast is -0.0652. No XYPhoc file carries the primary marker, so which of its runs was pooled to 25 is not known from the released files.

## Control

The control is each team's own primary run, scored the same way. Shares on the 25 cohort topics:

| Team | Primary run, pooled to 25: share | Alternate runs, pooled to 15: shares | Team contrast |
|---|---|---|---|
| approach0 | fusion_alph05: 0.0658 | a0 0.0923, fusion02_ctx 0.0818, fusion_alph02 0.0943, fusion_alph03 0.0826 | 0.0219 |
| DPRL | TangentCFT2ED: 0.0647 | TangentCFT2 0.1226, LTR 0.0672, MathAMR 0.1575, T-CFT2TED+MathAMR 0.0821 | 0.0426 |
| MathDowsers | L8: 0.0708 | latex_L8_a035 0.071, latex_L8_a040 0.0717 | 0.0006 |

The effect is uneven: DPRL's contrast is about twice approach0's, and MathDowsers' is near 0.

Mechanism check, with ranks 26 to 50 as the within-run control window: the primaries' judged fraction exceeds their alternates' by 0.3327 at ranks 16 to 25 (pooled for primaries only) and by 0.0056 at ranks 26 to 50 (pooled for neither). The contrast is 0.3271, interval 0.2783 to 0.3783; the lower bound is above 0.10, so the pool-depth signature is present. At ranks 16 to 25 the three primaries have judged fractions of 0.992, 1.0 and 0.988; their alternates range from 0.156 to 0.896.

PROTOCOL.md leaves the tie order inside the rank windows open. The record uses dedup order (stable score sort, ties in file order). Under trec_eval's tie order (descending document id) the contrast is 0.3171, interval 0.266 to 0.3684. Both lower bounds are above 0.10.

## Baseline and secondary checks

- Table 4 (Task 2, ARQMath-3 columns) on all 76 topics: 20 of 20 rows and 60 of 60 numbers (nDCG′, MAP′, P′@10) within 0.001 of the paper. 599,947 of 599,947 formula ids mapped to a visual id, 0 missing, 0 visual id conflicts. xy5 is scored on 66 of 76 topics and xy5IDF on 74 of 76; the other 18 runs on 76.
- Before the seal, a released-output replay of 3 runs matched 9 of 9 Table 4 numbers within 0.001 (largest difference 0.000474).
- Paired nDCG′ differences on the 25 cohort topics: TangentCFT2ED minus Tangent-S is 0.1692 (interval 0.1052 to 0.2328), the same order as Table 4. fusion_alph05 minus TangentCFT2ED is -0.016 (interval -0.0776 to 0.0447). That point order is the reverse of Table 4's 0.720 against 0.694 on 76 topics, but the interval contains 0, and the protocol said in advance that this pair needs about 140 topics to resolve. On 25 topics the pair cannot be ordered, so the reversal does not count against Table 4.
- Kendall's tau between the 20 runs ordered by mean nDCG′ and by mean nDCG0 on the cohort: 0.9684.

## Evidence labels

- Run-1 numbers: actual local execution (exit 0, 33.8 s by the receipt).
- Separately implemented local validation: validate/validate_extension.py imports nothing from src/ or scripts/, recomputes from the 22 pinned inputs, passed 37 of 37 checks and rejected 11 of 11 planted corruptions (results/extension-validation.json). It recomputed D as 0.021734, interval 0.0165 to 0.0275.
- Clean rerun: run-2, in the same locked environment with bytecode writes off, matched run-1 with 0 differences in every compared field; only timings were excluded (results/rerun.json).
- Not fresh reproduced: no new environment was built.

## What failed

- The material target. D is 0.0217, under the 0.05 the protocol named for "supported, material".
- The validator's first draft failed 7 checks. There were three causes, each fixed in the validator and none in the results: it required the cohort in sample order (the protocol fixes membership only, and the record lists it sorted); it read the rank windows in trec_eval's tie order; and it read the window skip rule one of two ways. Under the other skip reading, 4 of 20 runs (xy7o4, xy5, xy5IDF, formulaL) differ in the 26 to 50 fraction; the 13 team runs and the mechanism numbers are the same under both.
- The baseline replay was not rerun (see Unrun).

## Limits

- Scope: 13 runs, 3 teams and 25 topics from one evaluation with one pool design. The bootstrap resamples topics only; runs and teams are fixed, so the interval says nothing about other teams, labs or pool depths.
- D is a mean of 3 team contrasts, and one of them (MathDowsers, 0.0006) is near 0.
- The share measures how much nDCG′ depends on removing unjudged formulae, not whether those formulae were relevant.
- A primary run is also the team's chosen configuration, so the gap between primary and alternates mixes pool depth with run choice. The judged-fraction gap at ranks 26 to 50 (0.0056) is small next to ranks 16 to 25 (0.3327), which points to pool depth, but this design cannot separate the two fully.
- Scorer: pytrec_eval-terrier 0.5.11, with no cross-check against a trec_eval binary.
- The fusion02_ctx file name says auto while Table 4 marks it manual. It is one of approach0's alternates either way, so the label does not change D.
- No license statement was found for the released runs, qrels and formula index; they are used locally and not redistributed.
- Novelty was not searched, and the closest paper met in the reading, Sakai and Kando (2008), was not read. No claim of novelty is made.

## Unrun

With <root> the folder that holds toolkit/, projects/ and cache/, and <pkg> this package's folder under projects/, commands run from <root>/toolkit:

- Baseline replay rerun. scripts/run_baseline.py writes cache/visual_map_20runs.tsv.gz with exclusive create and refuses while that file exists. After moving that file aside: `python3 -m prt heavy -- sh -c 'cd <pkg> && environment/.venv/bin/python -B scripts/run_baseline.py ../../cache/datasets/arqmath3-task2 results/baseline-rerun'`. Its 9 numbers are inside the 60-number Table 4 check, which was rerun and validated.
- Fresh reproduction on a new machine: the steps in environment/README.md, starting with `uv sync --frozen --python 3.13`, then scripts/fetch_data.py, the tests and scripts/run_extension.py under a new run name.
- Cross-check against a trec_eval binary: trec_eval was not installed and no command was prepared.
- Novelty search: OpenAlex works citing Sakai and Kando (2008), and a search for "pool depth" with "condensed list" or "nDCG prime", for example `curl -s 'https://api.openalex.org/works?search=%22pool%20depth%22%20%22condensed%20list%22&per-page=50'`.
- Reading Sakai and Kando (2008).
- Which XYPhoc file was pooled as primary, and whether fusion02_ctx was manual or automatic. The released files do not say.
- Table 4 progress-test columns (ARQMath-1 and -2 topics): those runs were not located.
