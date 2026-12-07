"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


TEAMS = [("approach0", "fusion_alph05", ["a0", "fusion02_ctx", "fusion_alph02", "fusion_alph03"]),
         ("DPRL", "TangentCFT2ED", ["TangentCFT2", "LTR", "MathAMR", "T-CFT2TED+MathAMR"]),
         ("MathDowsers", "L8", ["latex_L8_a035", "latex_L8_a040"])]


def project_results():
    ext = json.load(open(os.path.join(PKG, "results", "extension", "run-1", "extension.json")))
    sec = ext["secondary"]
    table4 = sec["table4_all_76_topics"]
    runs = []
    for team, primary, alternates in TEAMS:
        for name in [primary] + alternates:
            file = table4[name]["file"]
            runs.append({"team": team, "name": name, "file": file, "role": "primary" if name == primary else "alternate",
                         "share": sec["per_run_share"][file], "judged_16_25": sec["per_run_judged_16_25"][file],
                         "judged_26_50": sec["per_run_judged_26_50"][file]})
    prim = ext["primary"]
    return {"n_cohort": ext["n_cohort"], "teams": ext["teams"], "runs": runs,
            "primary": {"D": prim["D"], "ci95": prim["ci95"], "per_team": prim["per_team"], "call": prim["call"]},
            "with_xyphoc": {"D": sec["with_xyphoc"]["D"], "ci95": sec["with_xyphoc"]["ci95"]},
            "mechanism": {k: ext["mechanism"][k] for k in ("dJ_16_25", "dJ_26_50", "contrast", "contrast_ci95")}}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
