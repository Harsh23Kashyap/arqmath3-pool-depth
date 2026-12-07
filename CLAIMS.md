# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. Pointers are package paths; after `#` is a JSON pointer into that file.

## C1 (separately implemented local validation)

On 25 ARQMath-3 Task 2 topics, alternate runs owed more of their nDCG′ to the removal of unjudged formulae than their own team's primary run did: D = 0.0217, 95% interval 0.0164 to 0.0275, over 13 runs from 3 teams.

Evidence: `results/extension/run-1/extension.json#/primary/D`; `results/extension/run-1/extension.json#/primary/ci95`; `results/extension/run-1/extension.json#/n_cohort`; `results/extension/run-1/extension.json#/teams`; `results/extension-validation.json#/recomputed/primary_endpoint`

Display values: 25, 0.0217, 95%, 0.0164, 0.0275, 13, 3

## C2 (separately implemented local validation)

That is under the 0.05 the protocol set for a material effect, so the registered call is "supported, below the 0.05 threshold"; 25 of 25 topics are discordant against a floor of 10.

Evidence: `results/extension/run-1/extension.json#/primary/call`; `results/extension/run-1/extension.json#/primary/discordant_topics`; `results/extension-validation.json#/recomputed/call`; `PROTOCOL.md`

Display values: 0.05, 25, 10

## C3 (separately implemented local validation)

The decision rule and the team rule were set after development results were seen; under the rule written earlier the same numbers are a tie, and with XYPhoc as a fourth team D is about 0 (interval -0.0113 to 0.0106).

Evidence: `results/exposure-ledger.md`; `results/extension/run-1/extension.json#/secondary/earlier_rule_call`; `results/extension/run-1/extension.json#/secondary/with_xyphoc/D`; `results/extension/run-1/extension.json#/secondary/with_xyphoc/ci95`; `results/extension-validation.json#/checks/24`

Display values: 0, -0.0113, 0.0106

## C4 (separately implemented local validation)

The team contrasts are 0.0219 for approach0, 0.0426 for DPRL and 0.0006 for MathDowsers.

Evidence: `results/extension/run-1/extension.json#/primary/per_team`; `results/extension-validation.json#/recomputed/per_team`

Display values: 0.0219, 0.0426, 0.0006

## C5 (separately implemented local validation)

The control is each team's primary run, whose share was 0.0658 (approach0), 0.0647 (DPRL) and 0.0708 (MathDowsers).

Evidence: `results/extension/run-1/extension.json#/secondary/per_run_share/approach0-task2-fusion_alpha05-manual-both-P.tsv`; `results/extension/run-1/extension.json#/secondary/per_run_share/DPRL-Task2-CFTED-auto-math-P.tsv`; `results/extension/run-1/extension.json#/secondary/per_run_share/MathDowsers-task2-L8-auto-math-P.tsv`; `results/extension-validation.json#/checks/27`

Display values: 0.0658, 0.0647, 0.0708

## C6 (separately implemented local validation)

At ranks 16 to 25, pooled for primary runs only, the primaries' judged fraction exceeded their alternates' by 0.3327; at ranks 26 to 50 the gap was 0.0056, a contrast of 0.3271 (interval 0.2783 to 0.3783).

Evidence: `results/extension/run-1/extension.json#/mechanism/dJ_16_25`; `results/extension/run-1/extension.json#/mechanism/dJ_26_50`; `results/extension/run-1/extension.json#/mechanism/contrast`; `results/extension/run-1/extension.json#/mechanism/contrast_ci95`; `results/extension-validation.json#/recomputed/mechanism_contrast`

Display values: 16, 25, 0.3327, 26, 50, 0.0056, 0.3271, 0.2783, 0.3783

## C7 (separately implemented local validation)

With trec_eval's tie order inside the rank windows the contrast is 0.3171 (interval 0.266 to 0.3684); both lower bounds are above the 0.10 the protocol set for the pool-depth signature.

Evidence: `results/extension-validation.json#/notes/2`; `results/extension/run-1/extension.json#/mechanism/pool_depth_signature`; `PROTOCOL.md`

Display values: 0.3171, 0.266, 0.3684, 0.10

## C8 (separately implemented local validation)

From the released runs and judgments, 60 of 60 Table 4 numbers (20 runs, Task 2, ARQMath-3 columns, 76 topics) came out within 0.001 of the paper.

Evidence: `results/extension/run-1/extension.json#/secondary/table4_within_0.001`; `results/extension/run-1/extension.json#/secondary/table4_all_76_topics`; `results/extension-validation.json#/recomputed/table4_rows_within_0.001`; `results/extension-validation.json#/checks/34`

Display values: 60, 4, 20, 2, 3, 76, 0.001

## C9 (separately implemented local validation)

599,947 of 599,947 formula ids in the 20 runs mapped to a visual id, with 0 conflicts.

Evidence: `results/baseline/baseline.json#/formula_ids_mapped`; `results/extension/run-1/extension.json#/visual_id_conflicts`; `results/extension-validation.json#/recomputed/visual_ids_mapped`

Display values: 599,947, 20, 0

## C10 (released-output replay)

Before the protocol was sealed, a released-output replay of 3 runs matched 9 of 9 Table 4 numbers within 0.001 (largest difference 0.000474).

Evidence: `results/baseline/baseline.json#/rows`; `BASELINE_FIDELITY.md`

Display values: 3, 9, 4, 0.001, 0.000474

## C11 (separately implemented local validation)

On the 25 topics, fusion_alph05 minus TangentCFT2ED is -0.016 (interval -0.0776 to 0.0447), the reverse of Table 4's point order (0.720 against 0.694 on 76 topics) but not resolvable at this size; TangentCFT2ED minus Tangent-S is 0.1692 (interval 0.1052 to 0.2328), the same order as Table 4.

Evidence: `results/extension/run-1/extension.json#/secondary/paper_ordering_on_cohort/fusion_alph05 > TangentCFT2ED`; `results/extension/run-1/extension.json#/secondary/paper_ordering_on_cohort/TangentCFT2ED > Tangent-S`; `results/extension-validation.json#/checks/30`; `results/extension-validation.json#/checks/31`; `results/baseline/baseline.json#/rows/1/reported/0` (Table 4 fusion_alph05, 0.720); `results/baseline/baseline.json#/rows/2/reported/0` (Table 4 TangentCFT2ED, 0.694)

Display values: 25, -0.016, -0.0776, 0.0447, 4, 0.720, 0.694, 76, 0.1692, 0.1052, 0.2328

## C12 (separately implemented local validation)

Ordering the 20 runs by nDCG′ and by nDCG with unjudged formulae kept gives a Kendall's tau of 0.9684.

Evidence: `results/extension/run-1/extension.json#/secondary/kendall_tau_ndcg_prime_vs_ndcg0/tau`; `results/extension-validation.json#/checks/32`

Display values: 20, 0.9684

## C13 (separately implemented local validation)

A validator that shares no code with the pipeline recomputed the results from the 22 pinned inputs, passed 37 of 37 checks and rejected 11 of 11 planted corruptions.

Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`

Display values: 22, 37, 11

## C14 (clean rerun)

A clean rerun in the same locked environment matched the first run in every compared field, with 0 differences.

Evidence: `results/rerun.json#/matched`; `results/rerun.json#/differences`

Display values: 0

## C15 (locally frozen)

The question, the 25-topic cohort rule, the decision rule and the runner were sealed before the run.

Evidence: `results/freeze.json`; `PROTOCOL.md`

Display values: 25

## C16 (locally frozen)

The result covers 13 runs from 3 teams on 25 topics under one pool design, and it measures dependence on removing unjudged formulae, not whether those formulae were relevant.

Evidence: `PROTOCOL.md`

Display values: 13, 3, 25

## C17 (unrun)

Not run: a fresh build on a new machine, a cross-check against a trec_eval binary, a novelty search and the baseline replay rerun.

Evidence: `PROTOCOL.md`; `results/rerun.json#/environment`; `FINDINGS.md`

## C18 (separately implemented local validation)

Per run on the 25 topics, as share, judged fraction at ranks 16 to 25 and judged fraction at ranks 26 to 50: approach0: primary fusion_alph05 0.0658, 0.9920, 0.2400; a0 0.0923, 0.5080, 0.2032; fusion02_ctx 0.0818, 0.5360, 0.2048; fusion_alph02 0.0943, 0.6400, 0.2128; fusion_alph03 0.0826, 0.6960, 0.2576. DPRL: primary TangentCFT2ED 0.0647, 1.0000, 0.3312; TangentCFT2 0.1226, 0.4080, 0.2032; LTR 0.0672, 0.5440, 0.2896; MathAMR 0.1575, 0.1560, 0.0928; T-CFT2TED+MathAMR 0.0821, 0.8560, 0.5232. MathDowsers: primary L8 0.0708, 0.9880, 0.2800; latex_L8_a035 0.0710, 0.8960, 0.3392; latex_L8_a040 0.0717, 0.8960, 0.3360.

Evidence: `results/extension/run-1/extension.json#/secondary/per_run_share`; `results/extension/run-1/extension.json#/secondary/per_run_judged_16_25`; `results/extension/run-1/extension.json#/secondary/per_run_judged_26_50`; `results/extension-validation.json#/checks/27`; `results/extension-validation.json#/checks/28`; `results/extension-validation.json#/checks/29`

Display values: 25, 16, 26, 50, 0.0658, 0.9920, 0.2400, 0.0923, 0.5080, 0.2032, 0.0818, 0.5360, 0.2048, 0.0943, 0.6400, 0.2128, 0.0826, 0.6960, 0.2576, 0.0647, 1.0000, 0.3312, 0.1226, 0.4080, 0.2032, 0.0672, 0.5440, 0.2896, 0.1575, 0.1560, 0.0928, 0.0821, 0.8560, 0.5232, 0.0708, 0.9880, 0.2800, 0.0710, 0.8960, 0.3392, 0.0717, 0.8960, 0.3360

## C19 (locally frozen)

I then measured how much of each run's nDCG′ comes from dropping unjudged formulae, and asked whether alternate runs, pooled to depth 15, depend on it more than their team's primary run, pooled to 25.

Evidence: `PROTOCOL.md` (sealed; the pool depths 25 and 15 with the paper page 14 citation); `FINDINGS.md`

Display values: 15, 25
