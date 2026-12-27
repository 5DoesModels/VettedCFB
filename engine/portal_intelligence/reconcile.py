"""Private cross-check only. No source row becomes a public fact automatically."""
import argparse,json,re,unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def norm(value):
    return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(value or "")).casefold())

def reconcile(board, source):
    index={(norm(r["name"]),norm(r["origin"])):r for r in board}
    seen=set();matched=set();missing=[];review=[];duplicates=0;invalid=0
    for row in source:
        name=(str(row.get("firstName") or "")+" "+str(row.get("lastName") or "")).strip()
        origin=row.get("origin");dst=row.get("destination")
        if not name or not origin:
            invalid+=1;continue
        key=(norm(name),norm(origin))
        fingerprint=(*key,norm(dst))
        if fingerprint in seen:
            duplicates+=1;continue
        seen.add(fingerprint)
        local=index.get(key)
        entry={"name":name,"origin":origin,"destination":dst}
        if local is None:
            missing.append(entry)
        else:
            matched.add(key)
            if norm(dst)!=norm(local.get("destination")):
                review.append({**entry,"board_destination":local.get("destination"),
                               "reason":"Destination discrepancy; verify independently"})
    return {"matched":len(matched),"duplicates":duplicates,"invalid":invalid,"missing":missing,"review":review}

def main():
    p=argparse.ArgumentParser(description="Compare an authorized local transfer export with verified reports. No publishing.")
    p.add_argument("export",type=Path,help="Private authorized CFBD JSON export; never commit this file")
    p.add_argument("--out",required=True,type=Path,help="Private output path outside the repository")
    a=p.parse_args()
    if a.out.resolve().is_relative_to(ROOT.resolve()):
        p.error("Output must be outside the repository; it contains source facts for private review.")
    data=json.loads(a.export.read_text())
    if not isinstance(data,list):p.error("Expected a JSON array of portal records")
    board=json.loads((ROOT/"engine/portal_intelligence/reports.json").read_text())["rows"]
    result=reconcile(board,data)
    with a.out.open("x") as f:json.dump(result,f,indent=2)
    print("Matched:",result["matched"],"missing:",len(result["missing"]),"review:",len(result["review"]),"duplicates:",result["duplicates"],"invalid:",result["invalid"])

if __name__=="__main__":main()
