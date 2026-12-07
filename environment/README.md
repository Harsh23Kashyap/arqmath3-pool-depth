# Environment

Setup on a fresh macOS or Linux machine with uv installed. Paths below are relative to the package root.

1. Create the locked environment:

   ```
   cd environment
   uv sync --frozen --python 3.13
   cd ..
   ```

   This installs exactly the versions in uv.lock (pytrec-eval-terrier 0.5.11, numpy 2.3.5, scipy 1.18.1, pytest 8.3.3). No package is built from source.

2. Download the inputs (about 0.53 GB, mostly the 406 MB formula index) to a data directory outside the package:

   ```
   environment/.venv/bin/python scripts/fetch_data.py <data_dir>
   ```

   Then compare `<data_dir>/SHA256SUMS` with environment/inputs.sha256. They must be identical.

3. Run the tests:

   ```
   environment/.venv/bin/python -m pytest -q tests/
   ```

4. Baseline fidelity check (3 runs against Table 4):

   ```
   environment/.venv/bin/python scripts/run_baseline.py <data_dir> results/baseline
   ```

   It refuses to overwrite an existing results/baseline/baseline.json.

5. The sealed extension run (only after the seal in results/freeze.json):

   ```
   environment/.venv/bin/python scripts/run_extension.py <data_dir> run-1
   ```

   It checks the seal and the input hashes and refuses to write into an existing run directory.

No credentials, network access during scoring, or GPU are needed.
