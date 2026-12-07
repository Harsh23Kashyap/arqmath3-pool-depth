"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    ext = json.load(open(os.path.join(PKG, "results", "extension", "run-1", "extension.json")))
    sec = ext["secondary"]
    shown = set(claims["C18"]["display_values"])
    if data["n_cohort"] != ext["n_cohort"] or data["teams"] != ext["teams"]:
        problems.append("cohort size or team list differs from extension.json")
    if len(data["runs"]) != 13:
        problems.append(f"expected 13 team runs, found {len(data['runs'])}")
    for run in data["runs"]:
        src = sec["table4_all_76_topics"].get(run["name"], {})
        if src.get("file") != run["file"]:
            problems.append(f"run {run['name']}: file differs from extension.json")
            continue
        for field, key in (("share", "per_run_share"), ("judged_16_25", "per_run_judged_16_25"), ("judged_26_50", "per_run_judged_26_50")):
            if run[field] != sec[key][run["file"]]:
                problems.append(f"run {run['name']}: {field} differs from extension.json")
            if format(run[field], ".4f") not in shown:
                problems.append(f"run {run['name']}: {field} as shown is not a C18 display value")
    prim = ext["primary"]
    if data["primary"] != {"D": prim["D"], "ci95": prim["ci95"], "per_team": prim["per_team"], "call": prim["call"]}:
        problems.append("primary endpoint differs from extension.json")
    if data["with_xyphoc"] != {"D": sec["with_xyphoc"]["D"], "ci95": sec["with_xyphoc"]["ci95"]}:
        problems.append("XYPhoc secondary differs from extension.json")
    if data["mechanism"] != {k: ext["mechanism"][k] for k in ("dJ_16_25", "dJ_26_50", "contrast", "contrast_ci95")}:
        problems.append("mechanism differs from extension.json")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
