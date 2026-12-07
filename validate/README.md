# validate

Standard library only; neither script imports anything from src/ or scripts/.

- validate_extension.py `<data_dir> <extension.json> [<out.json>]`: recomputes every reported number from the 22 pinned inputs with its own deduplication, nDCG, MAP and P@10, the paper's Table 4 values and the PROTOCOL.md rules, then plants 11 corruptions and checks that each is rejected. Without `<out.json>` it prints a summary and writes nothing. The kept record is results/extension-validation.json (37 of 37 checks pass).
- compare_rerun.py `<first run> <rerun> <out.json>`: compares two runs under the PROTOCOL.md tolerance (extension.json identical except "seconds", progress.jsonl identical except "t", and the receipts' return code, stdout and stderr). The kept record is results/rerun.json.
