#!/usr/bin/env python3
"""Read-only audit of the 2026 playoff roster-to-recruit linkage.

Uses the same match rules as playoff.py; it does NOT change grades, raw inputs,
or playoff.json. Writes a local CSV of unmatched athletes and candidate evidence.
Raw source files are intentionally gitignored. Keep this CSV outside site/.
"""
import argparse
import collections
import csv
import json
from pathlib import Path
import re
import unicodedata


def current_name(value):
    return (value or "").lower().replace(".", "").strip()


def review_name(value):
    text = unicodedata.normalize("NFKD", value or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    words = re.findall(r"[a-z0-9]+", text.lower().replace("'", "").replace("’", ""))
    if words and words[-1] in {"jr", "sr", "ii", "iii", "iv", "v"}:
        words.pop()
    return " ".join(words)


def read_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def run(recruits, rosters, field, year):
    by_id = {r["id"]: r for r in recruits if r.get("id")}
    by_name = collections.defaultdict(list)
    review = collections.defaultdict(list)
    for r in recruits:
        by_name[current_name(r.get("name"))].append(r)
        alias = review_name(r.get("name"))
        if alias:
            review[alias].append(r)
    history = collections.defaultdict(list)
    for y, roster in rosters.items():
        for x in roster:
            history[str(x["id"])].append((y, x["team"]))
    teams = {p["t"]: p for p in field}
    counts = {t: collections.Counter() for t in teams}
    rows = []
    for x in rosters[year]:
        team = x["team"]
        if team not in teams:
            continue
        count = counts[team]
        count["total"] += 1
        ids = x.get("recruitIds") or []
        direct = next((by_id[i] for i in ids if i in by_id), None)
        if direct is not None:
            count["id_match"] += 1
            continue
        name = f"{x.get('firstName', '')} {x.get('lastName', '')}".strip()
        player_id = str(x["id"])
        schools = {t for _, t in history[player_id]}
        earlier = sorted({t for y, t in history[player_id] if y < year and t != team})
        exact = [r for r in by_name[current_name(name)]
                 if (r.get("year") or 0) <= year and r.get("committedTo") in schools]
        if len(exact) == 1:
            count["name_history_match"] += 1
            continue
        count["unmatched"] += 1
        count["unmatched_prior_school"] += bool(earlier)
        name_candidates = [r for r in review.get(review_name(name), [])
                           if (r.get("year") or 0) <= year]
        history_candidates = [r for r in name_candidates if r.get("committedTo") in schools]
        if len(exact) > 1:
            reason = "ambiguous exact name and history"
        elif history_candidates:
            reason = "normalized-name history candidate: verify"
        elif name_candidates:
            reason = "name candidate outside known roster history: verify"
        elif ids:
            reason = "unresolved recruit ID; no name candidate"
        else:
            reason = "no linked recruit ID or name candidate"
        count["reason:" + reason] += 1
        rows.append({
            "team": team, "player": name, "athlete_id": player_id,
            "position": x.get("position") or "", "roster_recruit_ids": json.dumps(ids),
            "earlier_other_schools": " | ".join(earlier),
            "reason": reason,
            "exact_history_candidates": len(exact),
            "normalized_history_candidates": len(history_candidates),
            "review_candidates": json.dumps([
                {"id": r.get("id"), "name": r.get("name"), "school": r.get("committedTo"),
                 "class": r.get("year"), "stars": r.get("stars")}
                for r in name_candidates
            ], ensure_ascii=False),
        })
    return counts, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--recruits", required=True, type=Path)
    p.add_argument("--rosters", required=True, type=Path, help="directory containing ros_YYYY.json")
    p.add_argument("--playoff-json", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path, help="new local CSV; never point into site/")
    a = p.parse_args()
    if "site" in a.out.resolve().parts:
        p.error("keep raw review CSV outside the public site directory")
    if a.out.exists():
        p.error("output exists; use a fresh audit filename")
    field = read_json(a.playoff_json)["field"]
    years = {int(p.stem[-4:]): read_json(p) for p in a.rosters.glob("ros_????.json")}
    if 2026 not in years:
        p.error("ros_2026.json not found")
    counts, rows = run(read_json(a.recruits), years, field, 2026)
    names = ["team", "player", "athlete_id", "position", "roster_recruit_ids",
             "earlier_other_schools", "reason", "exact_history_candidates",
             "normalized_history_candidates", "review_candidates"]
    with a.out.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)
    print("Team | source roster | published roster | unmatched | published unmatched | unmatched with earlier other school")
    for team in field:
        c = counts[team["t"]]
        mismatch = "  CHECK SOURCE VERSION" if (c["total"], c["unmatched"]) != (team["n"], team["none"]) else ""
        print(f'{team["t"]} | {c["total"]} | {team["n"]} | {c["unmatched"]} | {team["none"]} | {c["unmatched_prior_school"]}{mismatch}')
    print(f"Review {len(rows)} unmatched rows. Candidates are NOT verified matches or walk-ons.")
    print("Audit only; no data files, research calculations or grades updated.")


if __name__ == "__main__":
    main()
