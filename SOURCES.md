# Sources

All checked or downloaded on 2026-12-02.

## Paper

- Overview of ARQMath-3 (2022): Third CLEF Lab on Answer Retrieval for Questions on Math (Working Notes Version). Behrooz Mansouri, Vít Novotný, Anurag Agarwal, Douglas W. Oard, Richard Zanibbi. CLEF 2022 Working Notes, CEUR-WS Vol-3180, pages 1 to 27.
  - URL: https://ceur-ws.org/Vol-3180/paper-01.pdf
  - Version: CEUR-WS paper-01, PDF created 2022-07-03, 27 pages, sha256 0806c37536e1632b7d36a816cb06e7a94a345b565dc9aac0e6da50b3174027ca
  - License: CC BY 4.0 (stated on page 1 and on the volume page)
  - Used for: the result to reproduce (Table 4, ARQMath-3 Task 2 columns), the evaluation protocol (sections 4.6 and 5.5) and the stated limitations.
- CEUR-WS Vol-3180 index: https://ceur-ws.org/Vol-3180/. Used to locate the overview and confirm its author list and page range.

## Data and evaluation code

- ARQMath backup: https://www.cs.rit.edu/~dprl/ARQMath-backup/ (linked from https://www.cs.rit.edu/~dprl/ARQMath/ as "Update, June 2024"). No license file or license statement found in the backup listing, Contents.txt or Collection/README_DATA.md. Used locally for re-scoring; nothing from it is redistributed.
  - Task 2 runs for ARQMath-3 topics: Runs/ARQMath-3/Task 2/ (20 TSV files, 1.5 MB to 10 MB each). Not downloaded yet; planned for the baseline stage.
  - Official qrels: Evaluation/ Scripts & Qrels/ARQMath-3/Task2/Qrel Files/qrel_task2_2022_official.tsv (210 KB). Not downloaded yet.
  - Formula index with visual ids: Formulas/latex_representation_v3.zip (406 MB). Not downloaded yet; it will go in the shared cache.
  - Index column layout: Formulas/README_formulas_V3.0.md, sha256 4656b8e91c441ea75cbebfca8304fc4e4add15b340f65e75bdcdaed40c651493. Used for the meaning of the visual-id and issue columns.
  - Evaluation scripts, Evaluation/ Scripts & Qrels/ARQMath-3/Task2/. They have no license, so they stay in private/ and the public pipeline reimplements them:
    - de_duplicate_2022.py, sha256 70b42f6446768ef4ff92a93c703da1c4fcfc0f3834746723e50ca2bdf6b2e6c1
    - task2_get_results.py, sha256 ce7bb0d9a106cd08e0db8fd2eb77144e359de7a59cfee2e24942527349f11a32
    - ReadME_Evaluation_Scripts.md, sha256 c593b4acf1fd1c194c0568939d2309fcab0716ab00cccdd4a6a8a4bc8222a97e
- ARQMathCode repository: https://github.com/ARQMath/ARQMathCode. The paper cites it for collection code (page 4, footnote 6). LICENSE, LICENSE.md and LICENSE.txt on the default branch (HEAD 5fb0adf776cdb7789614def9b9eb5788fc1cd830 on 2026-12-02) all returned HTTP 404, so no license was found.
- ARQMath-3 lab page: https://www.cs.rit.edu/~dprl/ARQMath/. Used for the organizer list and the link to the backup.

## Tools

- pytrec_eval-terrier 0.5.11: https://pypi.org/project/pytrec-eval-terrier/, source https://github.com/terrierteam/pytrec_eval. MIT License (LICENSE file read on the default branch, HEAD 986bb2b7b8cce931a5d691ffd9d48650e65ab740 on 2026-12-02). PyPI has macOS universal2 wheels for Python 3.10 to 3.15. Planned as the trec_eval-equivalent scorer.

## Selection checks

- OpenAlex work record for DOI 10.1145/3731120.3744589: https://api.openalex.org/works/doi:10.1145/3731120.3744589. Used for the authors, affiliations, abstract and open-access status of candidate 2.
- RIT directory page: https://www.rit.edu/directory/rxzvcs-richard-zanibbi, and personal page https://www.cs.rit.edu/~rlaz/. Used to confirm the RIT affiliation and the Department of Computer Science.
