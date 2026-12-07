# Ideas

## Candidates

1. Pool depth and the prime measures (chosen). Measure, per run, the share of nDCG′ that comes from removing unjudged visually distinct formulae, and compare each team's alternate runs (pooled to depth 15) with its primary run (pooled to depth 25). Needs only the released runs, qrels and index.
2. Unjudged as non-relevant. Re-rank all 20 runs with standard nDCG@1000 (unjudged visual ids kept with gain 0) and report how far the Table 4 ordering moves (Kendall's tau). Cheaper than candidate 1 but has no mechanism of its own; it is kept as a secondary measure of the chosen design.
3. H+M+L binarization. Recompute MAP′ and P′@10 with relevance level 1 instead of 2 and count ordering changes. Tests a stated convention, not a mechanism.
4. Tie-breaking and score order. Re-score each run with ties broken by submitted rank instead of by document id, and dedup by rank instead of score. A check on the evaluation code path, useful but narrow.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Sakai and Kando, "On Information Retrieval Metrics Designed for Evaluation with Incomplete Relevance Assessments", Information Retrieval (2008), cited by the overview as the source of nDCG′ (reference 13). Going by its title and the overview's summary, it concerns measures for incomplete judgments in general; it was not read here. Whether it or later work measures unequal pool depths within one pool is not known and is listed as unrun in PROTOCOL.md.

## Chosen hypothesis

H1: in ARQMath-3 Task 2, an alternate run's nDCG′ owes a larger share to the removal of unjudged formulae than its team's primary run's does, because alternates were pooled to 15 visually distinct formulae and primaries to 25.

Mechanism: the shallower pool leaves unjudged formulae at the alternate's ranks 16 to 25; removing them promotes its deeper judged formulae. The mechanism predicts a gap in judged fraction between primary and alternate at ranks 16 to 25 that is much larger than the gap at ranks 26 to 50, where neither run type was pooled by its own list.

Outcomes that can be told apart:
- Pool-depth explanation: H1 supported and the judged-fraction contrast (gap at 16 to 25 minus gap at 26 to 50) has a 95% interval above 0.10.
- Run difference, not depth: H1 supported but the contrast interval does not clear 0.10, so alternates have fewer judged formulae at every depth.
- Absorbed: a tie on the share (interval within plus or minus 0.01) even though the judged-fraction gap exists.
- Reversed: alternates owe a smaller share.
