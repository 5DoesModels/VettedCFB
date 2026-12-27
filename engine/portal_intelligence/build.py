"""Validate curated public movement reports; publish only derived, sourced facts."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
STATUSES = {"announced_intent", "entered", "reported_commitment",
            "confirmed_commitment", "returned", "enrolled"}
POSITIONS = {"QB","RB","WR","TE","OL","DL","EDGE","LB","DB","ST","ATH"}
COMMITTED = {"reported_commitment","confirmed_commitment","enrolled"}

def sources_valid(sources):
    domains=set()
    for src in sources:
        u=urlparse(src.get("url",""))
        if u.scheme!="https" or not u.hostname or not src.get("label"):
            raise ValueError("Invalid source")
        domains.add(u.hostname.removeprefix("www."))
    if len(domains)<2: raise ValueError("Two distinct source publishers required")

def validate(data):
    asof=date.fromisoformat(data["asof"])
    ids=set()
    people=set()
    for row in data["rows"]:
        person=(row["name"].casefold().strip(),row["origin"].casefold().strip())
        if not row["id"] or row["id"] in ids or person in people:
            raise ValueError("Duplicate player")
        ids.add(row["id"]);people.add(person)
        if row["position"] not in POSITIONS or row["status"] not in STATUSES:
            raise ValueError("Unknown position or status")
        if not row["name"].strip() or not row["origin"].strip(): raise ValueError("Missing identity")
        if date.fromisoformat(row["updated"])>asof: raise ValueError("Future update")
        if row["status"] in COMMITTED and (not row.get("destination") or row["destination"]==row["origin"]):
            raise ValueError("Commitment requires new destination")
        if row["status"] not in COMMITTED and row.get("destination"):
            raise ValueError("Uncommitted player cannot have destination")
        sources_valid(row["sources"])
    keys=set()
    for need in data.get("needs",[]):
        key=(need["school"],need["position"])
        if key in keys or need["position"] not in POSITIONS or date.fromisoformat(need["updated"])>asof:
            raise ValueError("Invalid or duplicate position context")
        keys.add(key);sources_valid(need["sources"])
    return data

def main():
    data=validate(json.loads((ROOT/"engine/portal_intelligence/reports.json").read_text()))
    # Explicit allowlist to avoid accidentally exposing private inputs.
    public={"asof":data["asof"],"scope":"curated early preview; not comprehensive",
            "rows":[{k:r.get(k) for k in ("id","name","position","origin","status","destination","updated","sources","production","eligibility")} for r in data["rows"]],
            "needs":[{k:r.get(k) for k in ("school","position","updated","note","sources")} for r in data.get("needs",[])]}
    (ROOT/"site/portal-intelligence.json").write_text(json.dumps(public,ensure_ascii=False,indent=2)+"\n")
    print(f"Validated {len(public['rows'])} records and {len(public['needs'])} position contexts.")

if __name__=="__main__": main()
