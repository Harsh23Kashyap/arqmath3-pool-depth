"""Check an exported run card against the site's data.json and claims.json. Exit 0 when it matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <card.json>
"""
import hashlib
import json
import os
import sys

WEBSITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEBSITE)
RUN_FIELDS = ("name", "file", "role", "share", "judged_16_25", "judged_26_50")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(WEBSITE, rel)
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def check(card, data, claim_ids):
    problems = []
    if card.get("schema") != 1:
        problems.append("schema is not 1")
    if card.get("kind") != "arqmath3 run comparison card":
        problems.append("not a run comparison card")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the site's data.json")
    ids = card.get("claim_ids") or []
    if not ids or any(i not in claim_ids for i in ids):
        problems.append(f"claim ids {ids} are not all in claims.json")
    team = card.get("team")
    if team not in data["teams"]:
        return problems + [f"team {team!r} is not one of {data['teams']}"]
    if card.get("cohort_topics") != data["n_cohort"]:
        problems.append("cohort_topics differs from data.json")
    if card.get("team_contrast") != data["primary"]["per_team"][team]:
        problems.append("team_contrast differs from data.json")
    runs = {r["name"]: r for r in data["runs"] if r["team"] == team}
    for key, role in (("primary", "primary"), ("compared", "alternate")):
        given = card.get(key) or {}
        src = runs.get(given.get("name"))
        if src is None:
            problems.append(f"{key} run {given.get('name')!r} is not a {team} run")
            continue
        if src["role"] != role:
            problems.append(f"{key} run {src['name']} is a {src['role']} run, expected {role}")
        for field in RUN_FIELDS:
            if given.get(field) != src[field]:
                problems.append(f"{key} run {src['name']}: {field} differs from data.json")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1]) as f:
        card = json.load(f)
    with open(os.path.join(PKG, "claims.json")) as f:
        claim_ids = {c["id"] for c in json.load(f)["claims"]}
    problems = check(card, load_data(), claim_ids)
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS run card: {card['team']}, {card['primary']['name']} against {card['compared']['name']}, data {card['data_sha256'][:12]}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
