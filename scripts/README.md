# scripts

Run from the package folder with the locked environment (environment/.venv/bin/python).

- fetch_data.py `<data_dir>`: downloads the 20 runs, the official qrels and the formula index, keeps files that already exist and writes `<data_dir>/SHA256SUMS`, which must equal environment/inputs.sha256.
- run_baseline.py `<data_dir> <out_dir>`: rescoring of 3 released runs against Table 4, run before the seal. It writes cache/visual_map_20runs.tsv.gz with exclusive create, so a rerun needs that file moved aside first.
- dev_power_check.py and dev_power_check_v2.py `<data_dir> <out_dir>` (v2 also takes `[out_name] [--all-teams]`): the development-slice checks on 19 topics, run before the seal (results/dev/).
- run_extension.py `<data_dir> <run_name>`: the sealed extension. It refuses to start if the seal or an input hash has changed, or if results/extension/`<run_name>`/ exists.
- receipt.py `<receipt.json.gz> -- <command>`: runs one command and keeps a gzip receipt (command, exit code, seconds, stdout, stderr).
