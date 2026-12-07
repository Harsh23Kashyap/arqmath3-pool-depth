# Data and licenses

## Our code and text

MIT (LICENSE): src/, scripts/, tests/, validate/, website/ (source, build scripts and tools) and the documents we wrote. No dependency requires a different license for this code.

## Paper

Overview of ARQMath-3 (2022): Third CLEF Lab on Answer Retrieval for Questions on Math, Behrooz Mansouri, Vít Novotný, Anurag Agarwal, Douglas W. Oard and Richard Zanibbi, CEUR-WS Vol-3180 paper-01, https://ceur-ws.org/Vol-3180/paper-01.pdf. Page 1 states CC BY 4.0. The PDF is not included here; run names, measure names and the Table 4 values we compare against are quoted from it with this credit.

## Data (not redistributed)

All from https://www.cs.rit.edu/~dprl/ARQMath-backup/, fetched by scripts/fetch_data.py:

- The 20 ARQMath-3 Task 2 run files under Runs/ARQMath-3/Task 2/ (19 participant runs and the Tangent-S baseline).
- The official judgments, qrel_task2_2022_official.tsv.
- The formula index, Formulas/latex_representation_v3.zip (406 MB), used only to map formula ids to visual ids.

We found no license statement for these files. They are used locally for rescoring and are not included in this package or on the site; the site and results/ hold only numbers we computed from them. environment/inputs.sha256 pins the sha256 of all 22 files, and every run checks them first.

## Evaluation scripts (not redistributed)

The organizers' Task 2 scripts (de_duplicate_2022.py and task2_get_results.py in the same backup) have no license file or statement. They were read to follow the method; no line is copied. src/arqmath_eval.py reimplements deduplication and the prime measures from the paper's description.

## Software

- pytrec_eval-terrier 0.5.11, MIT (https://github.com/terrierteam/pytrec_eval).
- numpy 2.3.5 and scipy 1.18.1, BSD license per their wheel metadata.
- pytest 8.3.3, MIT.
- Website build tools (not shipped in website/dist): Vite, TypeScript, esbuild and Rollup; versions and licenses in THIRD_PARTY_NOTICES.md.
