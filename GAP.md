# Gap

## Demonstrated

The ARQMath-3 overview (CEUR-WS Vol-3180 paper-01) reports Task 2 formula search results for 20 runs on 76 assessed topics (Table 4, page 25). Systems return up to 1,000 formula instances per topic. Evaluation works on visually distinct formulae: instances are mapped to visual ids, deduplicated from the top of each list, and unjudged visual ids are removed before nDCG′, MAP′ and P′@10 are computed (pages 14 and 16). The best manual run reaches 0.720 nDCG′ and the best automatic run 0.694 (page 16). Assumptions the paper states: unjudged formulae are dropped rather than counted as non-relevant, because relevant items may remain unfound (pages 11 and 12); H+M binarization for MAP′ and P′@10. The pools used different depths by run type: the first 25 visually distinct formulae of primary runs and the baseline, the first 15 of alternate runs (page 14).

## Reproducible here

All of Table 4's ARQMath-3 columns, from released files: the 20 run files, the official qrels and the formula index. The baseline check re-scored 3 of the 20 runs on all 76 topics and matched all 9 numbers within 0.001 (BASELINE_FIDELITY.md). The pipeline is a reimplementation, because the organizers' scripts carry no license. Every step is CPU arithmetic: one 21-second pass over the 1.92 GB uncompressed index, then scoring in seconds.

## Weakness

The prime measures remove unjudged formulae, and how many formulae are judged in a run's top ranks depends on how deep that run was pooled. An alternate run pooled to 15 visually distinct formulae has unjudged formulae at its ranks 16 to 25 whenever no other run pooled them; a primary run has almost none there. Removing them moves the alternate's deeper judged formulae up. The paper does not measure how much of each run's nDCG′ comes from this removal, or whether the share differs by pool depth. If it does, comparisons between a team's primary and alternate runs in Table 4 partly reflect the pool design rather than the systems. The paper notes a related limit in general terms only: relevant items may stay undiscovered (pages 11 and 12).

A second, smaller weakness found while re-scoring: the three XYPhoc run files all carry the alternate marker "a" in their names, and the file named xy5IDF holds the run tag "xy7o4-idf-2022", while Table 4 marks xy5IDF as the primary run. On the development topics, none of the three XYPhoc runs has its ranks 16 to 25 mostly judged (0.17 to 0.35, against 0.99 to 1.00 for the other teams' primary runs), so which XYPhoc run, if any, was pooled at depth 25 is unclear.

## Prior work

The overview cites Sakai and Kando (Information Retrieval, 2008) for nDCG′ and says it showed better discriminative power and somewhat better ranking stability under judgment ablation than bpref (section 4.6). Going by its title and the overview's summary, it concerns incomplete judgments in general; the paper itself was not read. Whether condensed-list measures interact with unequal pool depths inside one pool, as in ARQMath, was not searched at this depth; see IDEAS.md.

## Outcomes

- Useful: a measured share difference between alternate and primary runs, with the judged-fraction pattern at ranks 16 to 25 versus 26 to 50 showing whether pool depth explains it. Either direction is informative.
- Tie: the 95% interval for the difference lies within plus or minus 0.01 share points. The removal of unjudged formulae then absorbs the depth asymmetry for these teams, which supports the paper's choice of prime measures.
- Failure: the re-scoring does not reproduce Table 4, or the interval is too wide to call. Either is reported as such, not tuned.
