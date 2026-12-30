#!/usr/bin/env bash
# Set up a fresh workspace so the Vetted CFB build runs exactly as it did when the site was published.
#   1. pulls raw data (engine/bootstrap/pull_all.py; needs ~/cfbd_key.txt, about 460 API calls on a fresh workspace)
#   2. nflverse draft picks (public CSV)
#   3. lays out the working directories the engine scripts read (fixed paths, see README.md)
#   4. copies the repo's static inputs and applies the hand-verified fixes (engine/fixes/)
# Safe to re-run: downloads skip files that already exist. Never commits or prints the API key.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
ENGW=/home/claude/vetted-cfb/engine          # working copy of engine/ (model2.py runs here, reads data/)
CONCEPT=/home/claude/concept                 # where prep3/tpp/pred/tags/nfl/roster/rising run and write site files
test -s ~/cfbd_key.txt || test -n "${CFBD_KEY:-}" || curl -sf -o /dev/null https://api.collegefootballdata.com/conferences || { echo "missing CFBD key: put it in ~/cfbd_key.txt"; exit 1; }
python3 -c "import playwright" 2>/dev/null || pip install --break-system-packages -q playwright==1.63.0
python3 -c "import scipy" 2>/dev/null || pip install --break-system-packages -q scipy==1.18.1   # position-view intervals (prep3)
mkdir -p "$ENGW/data" "$CONCEPT/f" "$CONCEPT/cp" /home/claude/nfl /root/cfbd_pull /home/claude/foundation/raw_box

python3 "$REPO/engine/bootstrap/pull_all.py"
python3 "$REPO/engine/bootstrap/box_from_games.py"
test -s /home/claude/nfl/draft_picks.csv || curl -sfL -o /home/claude/nfl/draft_picks.csv \
  https://github.com/nflverse/nflverse-data/releases/download/draft_picks/draft_picks.csv

# engine working copy: scripts and static inputs from the repo (data/ keeps the pulled files)
(cd "$REPO/engine" && tar --exclude=./data -cf - .) | (cd "$ENGW" && tar -xf -)
cp "$REPO/engine/nv_links.json" "$ENGW/data/nv_links.json"
cp "$REPO/engine/research/lookup/lookup_merged.json" "$ENGW/data/lookup_merged.json"
cp "$REPO/engine/awards/coach_honors.json" "$ENGW/data/coach_honors.json"
python3 "$REPO/engine/fixes/apply_fixes.py"
(cd "$ENGW" && python3 link.py)               # data/links.json: draft pick -> recruit links

# the concept scripts are the repo's engine/research copies (the build runs them from $CONCEPT)
for f in prep3.py tpp.py tags.py pred.py; do cp "$REPO/engine/research/$f" "$CONCEPT/$f"; done
for f in nfl.py roster.py rising.py schoolstate.py; do cp "$REPO/engine/$f" "$CONCEPT/$f"; done
echo "WORKSPACE READY"
