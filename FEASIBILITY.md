# Feasibility

Checked 2026-12-02 on an Apple silicon laptop (macOS, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14.
- Locked in environment/uv.lock: pytrec-eval-terrier 0.5.11 (MIT, prebuilt wheel), numpy 2.3.5, scipy 1.18.1 (pulled in by pytrec-eval-terrier), pytest 8.3.3, packaging 26.4, pluggy 1.7.0.
- Install commands used, from environment/: `UV_CACHE_DIR=<cache>/uv uv lock --python 3.13`, then `uv sync --frozen --python 3.13`.

## Inputs

All from https://www.cs.rit.edu/~dprl/ARQMath-backup/, downloaded on 2026-12-02 by scripts/fetch_data.py into the shared cache (cache/datasets/arqmath3-task2/, outside the package). sha256 for all 22 files is in environment/inputs.sha256; the sealed runner refuses to start if any differs.

- 20 run files, Runs/ARQMath-3/Task 2/.
- qrel_task2_2022_official.tsv, 215,192 bytes, sha256 f68f5229338af8d78fd29d509c577d35671c4ddbae6d5144b730d7cd45db092b.
- latex_representation_v3.zip, 425,764,325 bytes (1.92 GB uncompressed, 101 TSV files), sha256 3e0c0c3019874267c17c92e2989431995c603c86f1ee16a5e2376eb3930409be.

No license statement was found for runs, qrels or index; they are used locally and not redistributed.

## Preflight

- Scorer tie rule: pytrec_eval ranks tied scores by document id in descending string order (two tied documents "9" and "10": "9" ranks first). pytrec_eval is a Python interface to the trec_eval C code; trec_eval itself was not run here, so its tie handling is confirmed only indirectly, by the 9-number baseline match. Covered by tests/test_pipeline.py.
- Unit tests: 13 of 13 passed (`environment/.venv/bin/python -m pytest -q tests/`, 0.97 seconds; log results/logs/pytest.log). One test runs the sealed runner end to end on synthetic files, so no cohort data is touched.
- Index pass: 21.0 seconds for all 599,947 formula ids in the 20 runs.
- Baseline: 9 of 9 Table 4 numbers within 0.001 (BASELINE_FIDELITY.md).
- Disk: the shared-cache input folder holds 531,235,516 bytes (0.53 GB); the package keeps a 3.3 MB derived visual-id map in its own cache/ folder, which manifests leave out.
- The organizers' evaluation scripts have no license and stay in private/third_party/; nothing public copies them.
