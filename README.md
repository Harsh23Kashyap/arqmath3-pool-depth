# Pool depth and nDCG′ in ARQMath-3 formula search

[Study website](https://harsh23kashyap.github.io/arqmath3-pool-depth/)

An independent rescoring of Table 4 of "Overview of ARQMath-3 (2022): Third CLEF Lab on Answer Retrieval for Questions on Math" (Mansouri, Novotný, Agarwal, Oard and Zanibbi, CEUR-WS Vol-3180 paper-01), plus one sealed follow-up measurement on the released Task 2 runs, and a static site that shows both.

## The question

In ARQMath-3 Task 2 (formula search), primary runs were pooled to their first 25 visually distinct formulae and alternate runs to their first 15 (paper page 14). nDCG′ removes unjudged formulae before scoring. Does an alternate run's nDCG′ owe more to that removal than its own team's primary run's does? The question, cohort, decision rule and runner were sealed before the run (PROTOCOL.md, results/freeze.json).

## The finding

- A run's share is 1 minus (sum of nDCG0 over topics) divided by (sum of nDCG′), where nDCG0 keeps unjudged formulae in place with gain 0. D is the mean over teams of (the alternates' mean share minus the primary's share).
- On 25 evaluation topics, over 13 runs from 3 teams (approach0, DPRL, MathDowsers): D = 0.0217, 95% bootstrap interval 0.0164 to 0.0275 (10,000 topic resamples).
- Control: each team's own primary run, with shares of 0.0658 (approach0), 0.0647 (DPRL) and 0.0708 (MathDowsers). Team contrasts: 0.0219, 0.0426 and 0.0006.
- Call under the protocol: "supported, below the 0.05 threshold". The target for a material effect (D of 0.05 or more) was missed.
- Caveats that go with the call: the decision rule and the team rule were set after development results were seen (results/exposure-ledger.md); under the rule written earlier the same numbers are a tie; with XYPhoc as a fourth team D is about 0 (interval -0.0113 to 0.0106).
- Mechanism: the primaries' judged fraction exceeds their alternates' by 0.3327 at ranks 16 to 25 and by 0.0056 at ranks 26 to 50, a contrast of 0.3271 (interval 0.2783 to 0.3783). Under trec_eval's tie order it is 0.3171 (interval 0.266 to 0.3684).

FINDINGS.md has the full result, and CLAIMS.md and claims.json hold every number with its evidence pointer.

## What was reproduced, extended and built

- Reproduced: Table 4, Task 2, ARQMath-3 columns, from the released runs, official judgments and formula index. 60 of 60 numbers (nDCG′, MAP′, P′@10 for 20 runs on 76 topics) are within 0.001 of the paper; 599,947 of 599,947 formula ids map to a visual id.
- Extended and measured: the share endpoint, the control and the rank-window mechanism check above, on a seeded 25-topic cohort kept apart from the 19 development topics.
- Built: a one-page static site (website/) with the paper's numbers beside ours and a run bench (team list, judged-rank strips, a compare picker and an export of the shown run pair as a run card, which website/tools/check_export.py checks).

## Install and run

Requirements: uv, Python 3.13, Node.js with npm. Paths are relative to this folder.

```
cd environment && uv sync --frozen --python 3.13 && cd ..
environment/.venv/bin/python scripts/fetch_data.py <data_dir>
diff <data_dir>/SHA256SUMS environment/inputs.sha256
environment/.venv/bin/python -m pytest -q tests/
```

`<data_dir>` is any folder outside this one; the download is about 0.53 GB. The tests use synthetic files only.

Validators and rerun:

```
python3 validate/validate_extension.py <data_dir> results/extension/run-1/extension.json
python3 validate/compare_rerun.py run-1 run-2 <out.json>
```

The first recomputes every reported number from the pinned inputs and imports nothing from src/ or scripts/. The second compares the sealed run with its clean rerun. A new run of the sealed extension needs a run name that does not exist yet:

```
environment/.venv/bin/python scripts/run_extension.py <data_dir> <new_run_name>
```

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

`npm run build` writes website/dist/; `npm run check` compares every field in dist/data.json with claims.json and results/; `npm run preview` serves on 127.0.0.1. Set `SITE_BASE` to the path the host serves the site under (default `./`).

## Evidence labels

- Run-1 numbers: actual local execution, and separately implemented local validation (37 of 37 checks pass, 11 of 11 planted corruptions rejected).
- Run-2: clean rerun in the same locked environment, 0 differences in every compared field.
- The 9-number baseline before the seal: released-output replay.
- Protocol and runner: locally frozen.
- Site: locally QA checked (40 of 40 checks).
- Not fresh reproduced: no new environment was built.

## Limits

- 13 runs, 3 teams and 25 topics from one evaluation with one pool design. The bootstrap resamples topics only.
- D is a mean of 3 team contrasts, and MathDowsers' (0.0006) is near 0.
- The share measures dependence on removing unjudged formulae, not whether those formulae were relevant.
- Primary and alternate runs differ in the team's choice of configuration as well as in pool depth; the design cannot fully separate the two.
- No cross-check against a trec_eval binary. Novelty was not searched; no novelty claim is made.

## Licenses and credits

- Our code and text: MIT (LICENSE). DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md cover the paper (CC BY 4.0), the data (no license statement found, so not redistributed) and the tools.
- Paper and data: the ARQMath organizers, https://www.cs.rit.edu/~dprl/ARQMath/.

Built by Harsh Kashyap.

An independent study of Overview of ARQMath-3: Third CLEF Lab on Answer Retrieval for Questions on Math; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
