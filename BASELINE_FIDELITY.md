# Baseline fidelity

Written 2026-12-02 before the baseline script ran. Evidence label for the check: released-output replay (the released runs are re-scored; nothing is retrained).

## Reported

Overview of ARQMath-3 (2022), CEUR-WS Vol-3180 paper-01, Table 4 on page 25, ARQMath-3 columns (76 topics). The development slice is 3 of the 20 runs, scored on all 76 topics, because Table 4 reports only means over all topics:

| Table 4 row | Run file | nDCG′ | MAP′ | P′@10 |
|---|---|---|---|---|
| Tangent-S (baseline) | Baseline-task2-TangentS-auto-math-p.tsv | 0.540 | 0.336 | 0.511 |
| fusion_alph05 (approach0, manual primary) | approach0-task2-fusion_alpha05-manual-both-P.tsv | 0.720 | 0.568 | 0.688 |
| TangentCFT2ED (DPRL, automatic primary) | DPRL-Task2-CFTED-auto-math-P.tsv | 0.694 | 0.480 | 0.611 |

Reported ordering on nDCG′: fusion_alph05 > TangentCFT2ED > Tangent-S (page 16 text: best manual run 0.720, best automatic run 0.694).

## Ours

- Same released runs, same official qrels (qrel_task2_2022_official.tsv, 11,538 rows, 76 topics), same formula index (latex_representation_v3.zip, visual id from column 6).
- The organizers' scripts are not run (no license). src/arqmath_eval.py reimplements them: score-descending stable sort, first instance per visual id, formula ids missing from the index skipped, visual ids not in the topic's qrels dropped.
- Scorer: pytrec_eval-terrier 0.5.11 instead of a trec_eval binary. Checked before the baseline: it breaks score ties by document id in descending string order, the rule in trec_eval. The trec_eval version behind Table 4 is not stated.
- Averaging: over topics present in both the run and the qrels, as trec_eval without -c does. nDCG′ uses raw relevance 0 to 3 as gains; MAP′ and P′@10 use relevance level 2.

## Tolerance

Stated before running: each of the 9 numbers must match Table 4 within 0.001 absolute (Table 4 rounds to 3 decimals, and the trec_eval version may differ). The nDCG′ ordering of the 3 runs must match. A miss on any number is a discrepancy to explain before the seal, not a number to tune away.

## Verdict

Within tolerance. Run on 2026-12-02 (evidence label: released-output replay). Receipt: private/receipts/receipt-baseline.json.gz (kept private because it records local absolute paths); record: results/baseline/baseline.json; log: results/logs/baseline.log.

| Table 4 row | nDCG′ reported / ours | MAP′ reported / ours | P′@10 reported / ours |
|---|---|---|---|
| Tangent-S | 0.540 / 0.539744 | 0.336 / 0.336338 | 0.511 / 0.510526 |
| fusion_alph05 | 0.720 / 0.720303 | 0.568 / 0.568397 | 0.688 / 0.688158 |
| TangentCFT2ED | 0.694 / 0.694106 | 0.480 / 0.480016 | 0.611 / 0.610526 |

- 9 of 9 numbers are within 0.001; the largest absolute difference is 0.000474 (P′@10 for two runs). Each value rounds to the Table 4 figure.
- The nDCG′ ordering matches: fusion_alph05 > TangentCFT2ED > Tangent-S.
- Each run was scored on 76 of 76 topics. All 599,947 formula ids in the 20 runs were found in the index; no formula id carried two different visual ids across the 101 index files. The index pass took 21.0 seconds.
- Not checked here: the other 17 runs (51 numbers). The sealed run recomputes all 60 Table 4 numbers as a secondary output.
- Found while preparing the slice, recorded and not resolved: the file XYPhoc-task2-xy5IDF-auto-math-a-2022.tsv holds run tag "xy7o4-idf-2022", and all three XYPhoc file names carry the alternate marker "a" while Table 4 marks xy5IDF as primary. DPRL-Task2-LTR-auto-math-A.tsv and DPRL-Task2-MathAMR-auto-both-A.tsv both hold run tag "CFT". DPRL-Task2-RRAMRCFTED-auto-both-A.tsv has 181,951 rows for 100 topics, more than 1,000 per topic. The runs cover 100 topics (89 for xy5); 76 are assessed.
