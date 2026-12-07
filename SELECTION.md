# Paper selection

Checked 2026-12-02. Speed-first selection: at most two candidates, taking the first that passes the feasibility gate (CPU-only Apple laptop, free pip or npm tools, public data, primary experiment plus its clean rerun under about 30 minutes). Candidate 1 passed, so candidate 2 was only checked as far as its access step.

## Candidate 1: Overview of ARQMath-3 (2022), Task 2 formula search results

- Title: Overview of ARQMath-3 (2022): Third CLEF Lab on Answer Retrieval for Questions on Math (Working Notes Version)
- Venue and year: CLEF 2022 Working Notes, CEUR Workshop Proceedings Vol-3180, pages 1 to 27, 2022
- Authors (from page 1 of the PDF): Behrooz Mansouri (Rochester Institute of Technology), Vít Novotný (Masaryk University), Anurag Agarwal (Rochester Institute of Technology), Douglas W. Oard (University of Maryland), Richard Zanibbi (Rochester Institute of Technology). Zanibbi is author 5 of 5 and is listed first among the lab organizers on https://www.cs.rit.edu/~dprl/ARQMath/.
- Open-access URL: https://ceur-ws.org/Vol-3180/paper-01.pdf (page 1 states CC BY 4.0)
- Code: the organizers' Task 2 evaluation scripts (de_duplicate_2022.py, task2_get_results.py) in the ARQMath backup at https://www.cs.rit.edu/~dprl/ARQMath-backup/ under Evaluation. No license file or statement found: the backup README has none, and the ARQMathCode GitHub repository has no LICENSE, LICENSE.md or LICENSE.txt on the default branch (HTTP 404 for each on 2026-12-02). The scripts are kept in private/ only; the public pipeline reimplements the two steps (visual-id deduplication, then prime measures) with pytrec_eval-terrier 0.5.11 (MIT, LICENSE file read; prebuilt macOS universal2 wheels for Python 3.10 to 3.15 on PyPI).
- Data: the 20 ARQMath-3 Task 2 runs (19 participant runs plus the Tangent-S baseline, 1.5 MB to 10 MB each), the official qrels qrel_task2_2022_official.tsv (210 KB), and the formula index latex_representation_v3.zip (406 MB, needed for the formula-to-visual-id map), all public on the RIT server with no login. No license statement found for runs, qrels or index files. They are used locally for re-scoring and not redistributed; the 406 MB index goes in the shared cache.
- Feasibility gate:
  - Authorship: pass (verified on the PDF).
  - Access: pass (open PDF, CC BY 4.0).
  - Artifact: pass (released runs, qrels and the exact evaluation scripts).
  - Data: pass (public, about 0.5 GB in total).
  - Compute fit: pass by estimate, unmeasured. Scoring is CPU-only arithmetic. The slow step is one streaming pass over the formula index (about 28 million formulae per the paper, page 4). Keeping only the formula ids that appear in the 20 runs (at most 20 x 76 x 1,000 = 1.52 million) keeps memory small. Conservative estimate: 10 minutes per full run, 20 minutes with the clean rerun.
  - Scale: pass. The full result (76 topics, 20 runs, 3 measures) fits, so nothing has to be scaled down.
  - Tooling: pass (pip wheel; no compile-from-source; no wall-clock timing claims involved).
- Result to reproduce: Table 4 (page 25), ARQMath-3 columns: nDCG′, MAP′ and P′@10 for 20 runs over 76 topics, 60 numbers in total. The headline values: 0.720 nDCG′ for the best manual run (approach0 fusion_alph05) and 0.694 for the best automatic run (DPRL TangentCFT2ED).
- Substance scores:
  - Scientific value: 21/30. This is the official results table of the main formula search benchmark. Rebuilding it checks the visual-id deduplication and prime-measure pipeline that later formula retrieval papers rely on.
  - Centrality: 23/25. Zanibbi co-organized ARQMath; formula search is his core area, and runs from his lab (DPRL, XYPhoc) are in the table.
  - Headroom: 14/20. Follow-up questions the released data can answer: how system rankings move when unjudged formulae count as non-relevant instead of being removed, or with H+M+L instead of H+M binarization. Another: whether pooling depth (25 visually distinct formulae for primary runs, 15 for alternates) favors pooled runs.
  - Scale invariance: 15/15. Runs at full scale.
  - Application and fit: 8/10. Evaluation methodology for math-aware search, CPU only, pip only.
  - Total: 81/100.

## Candidate 2: Math Formula Graph Retrieval Using Contrastive Learning Over Visual and Semantic Embeddings

- Venue and year: ICTIR 2025 (ACM SIGIR International Conference on the Theory of Information Retrieval), DOI 10.1145/3731120.3744589
- Authors (OpenAlex record): Bryan Amador (Rochester Institute of Technology), Richard Zanibbi (Rochester Institute of Technology). Zanibbi is author 2 of 2. Not checked against the paper itself, because no full text was available.
- Open-access URL: none found. OpenAlex on 2026-12-02 reports is_oa false, oa_status closed, and no repository full text.
- Code and data licenses: not looked up, because the gate stopped at access.
- Feasibility gate: fails on access at the time of checking. The abstract (OpenAlex) describes two Relational Graph Convolutional Networks trained jointly with a contrastive loss, evaluated on ARQMath and NTCIR-12. A compute check would have to size that training on a CPU; it was not done.
- Substance scores: not scored, because the gate failed before scoring.

## Chosen paper

Chosen paper: Overview of ARQMath-3 (2022): Third CLEF Lab on Answer Retrieval for Questions on Math (Working Notes Version), CEUR-WS Vol-3180, paper 1. The reproduced result is Table 4, ARQMath-3 Task 2 columns (nDCG′, MAP′, P′@10 for 20 runs over 76 topics).

Why it won: it is the first candidate that passed every gate item. It also matches the preferred experiment type for this area: re-scoring released retrieval runs against released relevance judgments, at full scale, on a CPU, with a pip wheel. Candidate 2 has no open full text.
