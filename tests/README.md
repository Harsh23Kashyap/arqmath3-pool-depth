# tests

`environment/.venv/bin/python -m pytest -q tests/` from the package folder. test_pipeline.py checks run-file reading, deduplication and tie order, the unjudged gap, the prime measures, the topic split, the judged-fraction window, the team rule, the verdict order, the runner's seal and input-hash refusals, and the saved baseline record against Table 4; one test runs scripts/run_extension.py end to end on synthetic files. No download is needed. Last local result: 13 of 13 passed (results/logs/pytest.log).
