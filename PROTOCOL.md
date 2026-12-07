# Protocol: pool depth and the share of nDCG′ from dropping unjudged formulae

## Status at registration

UNRUN; locally frozen on 2026-12-02. The extension has not run. This file, the runner, the library code, the tests, the lockfile and the input hashes are sealed in results/freeze.json. Everything looked at before the seal is listed in results/exposure-ledger.md.

## Question

In ARQMath-3 Task 2, primary runs were pooled to their first 25 visually distinct formulae and alternate runs to their first 15 (paper page 14). nDCG′ removes unjudged formulae before scoring. Does an alternate run's nDCG′ depend more on that removal than its own team's primary run's does?

## Hypothesis

H1: the share of nDCG′ that comes from removing unjudged visual ids is larger for a team's alternate runs than for its primary run (D > 0, defined below). Mechanism: unjudged formulae at the alternates' ranks 16 to 25, left there by the shallower pool, are removed and the alternates' deeper judged formulae move up.

## Data

Released files only, pinned by sha256 in environment/inputs.sha256: the 20 ARQMath-3 Task 2 run files, qrel_task2_2022_official.tsv (11,538 judgments, 76 topics, relevance 0 to 3) and latex_representation_v3.zip (visual id from column 6). Source: https://www.cs.rit.edu/~dprl/ARQMath-backup/. No license statement was found; the files are used locally and not redistributed.

## Evaluation cohort

Rule fixed now, in src/split.py: sort the 76 assessed topics by id; every fourth topic (19) is the development slice, used before the seal; from the other 57, a seeded sample (random.Random(20261202).sample, 25 topics) is the evaluation cohort. Size: the development slice gave a bootstrap SE of 0.0045 for D on 19 topics, so a 95% interval half-width of 0.01 needs about 15 topics (19 x (1.96 x 0.0045 / 0.01)^2 = 14.8). A factor of 1.5 for the noise in an SE estimated on 19 topics gives 23. A floor of 25 topics, my choice so the topic bootstrap has enough units, sets the size at 25 of the 57. No cohort topic's extension measures were computed before the seal.

Runs: teams with a primary run file carrying the "-P" marker and at least one alternate with Table 4 nDCG′ of 0.05 or more. That is approach0 (1 primary, 4 alternates), DPRL (1 primary, 4 alternates) and MathDowsers (1 primary, 2 alternates): 13 runs. Excluded: JU_NITS (its two alternates have Table 4 nDCG′ 0.016 and 0.000), XYPhoc (no file carries "-P"; on the development topics none of its runs has ranks 16 to 25 mostly judged), and the Tangent-S baseline (no team).

## Methods

src/arqmath_eval.py reimplements the organizers' pipeline: sort each topic's formula instances by score (stable, so ties keep file order), keep the first instance of each visual id, skip formula ids missing from the index. Two lists per run and topic:

- prime list: visual ids judged for the topic (any relevance), as in the official evaluation;
- full list: every deduplicated visual id, unjudged ones kept in place with gain 0.

Both are scored with pytrec_eval-terrier 0.5.11 measure ndcg (raw relevance 0 to 3 as gains, ties by descending document id). nDCG′(t) comes from the prime list, nDCG0(t) from the full list; a topic with no items scores 0. For run r over topics T, S_r(T) = 1 minus (sum of nDCG0) / (sum of nDCG′). For each team, the team contrast is the mean S over its alternates minus S of its primary; D is the mean of the 3 team contrasts.

Mechanism check (one): for ranks 16 to 25 and 26 to 50 of the full list, the judged fraction per run and topic (topics whose list is shorter than the window are skipped). dJ(window) = team mean of (primary minus mean of alternates). Contrast = dJ(16 to 25) minus dJ(26 to 50). Pool-depth signature present if the contrast's 95% interval lower bound exceeds 0.10.

## Control

Each team's own primary run: same team, same collection, same submission round, scored the same way; it differs in pool depth (25) and in being the team's chosen run. For the mechanism, ranks 26 to 50 serve as the within-run control window, because no run was pooled that deep from its own list.

## Primary endpoint

D on the 25 cohort topics, with a 95% percentile bootstrap interval. Numerical target for "supported, material": D of 0.05 or more with the interval above 0. The call is taken in this order: reversed (interval upper bound below 0); tie (interval inside minus 0.01 to plus 0.01); supported, material (interval above 0 and D of 0.05 or more); supported below the 0.05 threshold (interval above 0, D under 0.05); otherwise inconclusive. If fewer than 10 cohort topics are discordant (a nonzero per-topic difference between alternate and primary gaps for at least one team), the call is inconclusive.

## Analysis plan

- Independent unit: the topic. Runs and teams are fixed, not sampled; all 13 runs are recomputed together inside each bootstrap resample, which keeps their correlation across topics.
- Clustering: runs within a team share topics and tooling; the team contrast is formed before averaging, so each team counts once.
- Minimum detectable effect: with the development SE scaled to 25 topics (0.0045 x (19/25)^0.5 = 0.0039), about 0.011 at 80% power and two-sided 5% (2.8 x SE).
- Discordant-pair floor: 10 of 25 cohort topics, as above.
- Equivalence margin for a tie: plus or minus 0.01 share points.
- Method: 10,000 percentile bootstrap resamples over cohort topics, seed 20261202 (scripts/run_extension.py).
- Inconclusive: an interval that contains 0 and reaches beyond plus or minus 0.01, or a missed discordant floor.
- Expected from the development slice, stated so it can be checked: D was 0.0273 (interval 0.0192 to 0.0367) on 19 development topics, so "supported below the 0.05 threshold" is the most likely call. That estimate shaped the decision rule (exposure ledger, item 5).

## Secondary measures

All are reported whatever the primary call is.

1. The rule written before development checks 2 and 3: material at 0.05 with interval above 0, tie inside plus or minus 0.03.
2. D with XYPhoc included (4 teams, Table 4 primary label), a sensitivity analysis for the team rule chosen after development check 2.
3. Per-run share S and judged fractions at ranks 16 to 25 and 26 to 50, on the cohort topics, for all 20 runs.
4. Paper ordering on the cohort: paired bootstrap of per-topic nDCG′ differences for fusion_alph05 minus TangentCFT2ED and TangentCFT2ED minus Tangent-S. The development slice says the second pair is resolvable with 5 topics; the first is not (Table 4 gap 0.026 with a per-topic SD near 0.157 needs about 140 topics, more than the 76 the paper has), so only its point ordering is checked.
5. Kendall's tau between the 20 runs ordered by mean nDCG′ and by mean nDCG0 on the cohort.
6. All 60 Table 4 numbers on all 76 topics, each against Table 4 within 0.001.

## Costs

CPU only. The index pass took 21.0 seconds in the baseline; scoring 20 runs and 4 x 10,000 bootstrap resamples are estimated at under 2 minutes in total, not measured. No downloads at run time; inputs are 0.53 GB in the shared cache.

## Rerun tolerance

The run is deterministic (fixed seeds, locked scorer, pinned inputs). A clean rerun into a new run directory must reproduce extension.json exactly, except the "seconds" field and the progress timings. Any other difference is a failure to explain.

## Failure handling

- The runner refuses to start if the seal is broken, if any input differs from environment/inputs.sha256, or if the run directory exists.
- A crash keeps the run directory, its progress.jsonl and the receipt. The fix goes in AMENDMENT-1.md (numbered on), and the rerun uses a new run name. No failed run is deleted.
- If the Table 4 secondary check misses for some runs, the primary endpoint is still reported, with the misses listed next to it.

## Validation scope

The result speaks to these 13 runs from 3 teams on 25 ARQMath-3 Task 2 topics under this lab's pool design. It does not estimate the effect for other teams, labs or pool depths, and it measures dependence on removing unjudged formulae, not whether the removed formulae were relevant. Primary and alternate runs also differ in being each team's chosen configuration, so a supported H1 without the pool-depth signature cannot be put down to pool depth.

## Unrun

- The extension itself. With <root> the research folder that holds toolkit/, projects/ and cache/, and <pkg> this package's folder under projects/, run from <root>/toolkit: `python3 -m prt heavy -- sh -c 'cd <pkg> && environment/.venv/bin/python scripts/receipt.py results/extension/receipt-run-1.json.gz -- environment/.venv/bin/python scripts/run_extension.py ../../cache/datasets/arqmath3-task2 run-1'`. Relative paths keep local folder names out of the receipt.
- The clean rerun: the same command with receipt-run-2.json.gz and run-2.
- Novelty search, skipped at quick depth: OpenAlex works citing Sakai and Kando (2008), and a search for "pool depth" with "condensed list" or "nDCG prime".
- Reading Sakai and Kando (2008) itself.
- A cross-check against a trec_eval binary; trec_eval was not installed.
- Resolving which XYPhoc file was pooled as primary, and the fusion02_ctx manual or automatic label; both need information the released files do not give.
- Table 4 progress-test columns (ARQMath-1 and -2 topics); those runs were not located.
