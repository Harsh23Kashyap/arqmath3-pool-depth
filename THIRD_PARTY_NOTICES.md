# Third-party notices

## Design method

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://x.com/heydamir), commit 620163e, licensed under CC BY 4.0. Its SKILL.md and references/signs.md guided the site's design passes and the review in website/UNSLOP_REVIEW.md. No Unslop file is copied into this package; the review quotes sign names only.

## Paper

- Overview of ARQMath-3 (2022), Behrooz Mansouri, Vít Novotný, Anurag Agarwal, Douglas W. Oard and Richard Zanibbi, CEUR-WS Vol-3180 paper-01, licensed under CC BY 4.0. Run names and measure names on the site come from its Table 4.

## Data

- The ARQMath-3 Task 2 runs, official judgments and formula index from https://www.cs.rit.edu/~dprl/ARQMath-backup/ carry no license statement that we found. They are used locally for rescoring and are not redistributed; the site shows only numbers we computed from them.

## Evaluation scripts

- The organizers' Task 2 scripts (de_duplicate_2022.py, task2_get_results.py) from https://www.cs.rit.edu/~dprl/ARQMath-backup/ carry no license that we found. No line is copied; src/arqmath_eval.py reimplements the method from the paper's description.

## Software

- pytrec_eval-terrier 0.5.11 (https://github.com/terrierteam/pytrec_eval), MIT License: the scorer, installed as a wheel in environment/.
- numpy 2.3.5 and scipy 1.18.1 (BSD license per their wheel metadata) and pytest 8.3.3 (MIT), installed as wheels from environment/uv.lock.
- Website build tools, installed from npm and not shipped in website/dist: Vite 7.3.8 (MIT), TypeScript 5.9.3 (Apache-2.0), esbuild 0.28.2 (MIT), Rollup 4.69.2 (MIT).
