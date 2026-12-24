#!/usr/bin/env bash
# Full Vetted CFB build: engine data -> site files.  Usage: engine/bootstrap/build.sh [SITE_DIR]
#   SITE_DIR defaults to the repo's site/. Pass a scratch copy (e.g. /tmp/site_rebuild) to compare with what is published.
# Requires engine/bootstrap/setup_workspace.sh first. Logs go to /tmp/b_*.log. Stops on the first error.
set -euo pipefail
export PYTHONHASHSEED=0     # identical output on every run (set and dict order)
export MATS="${MATS:-1}" DEV2="${DEV2:-1}"   # methodology v1.6: draft timing by group; coach development within level, per player, shrunk
# methodology v1.7 (JC Dec. 23): no predecessor penalty; transfers within level; school grades on SRS
export LKSEP="${LKSEP:-0}" P_HONW="${P_HONW:-0}" P_TRLF="${P_TRLF:-1}" P_STSRS="${P_STSRS:-1}"   # LKSEP=1 (drafted-only lookup records left out of expectation fits) awaits JC's OK of its letter list
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
SITE="${1:-$REPO/site}"
E=/home/claude/vetted-cfb/engine
C=/home/claude/concept
R="$REPO/engine/research"
# Always run the repository's scripts: copy them over the workspace copies made by setup_workspace.sh, so an edit in the repo
# can never be silently ignored by a build (methodology audit, Dec. 22: model2.py edits had no effect without this).
cp "$REPO/engine/model2.py" "$E/model2.py"
for f in prep3 tpp tags pred; do cp "$R/$f.py" "$C/$f.py"; done
for f in nfl roster rising schoolstate; do cp "$REPO/engine/$f.py" "$C/$f.py"; done

# engine: expected/actual draft points per signee
(cd "$E" && python3 model2.py > /tmp/b_model2.log)
cd "$C"
python3 "$R/moveup_credit.py" $E/data/pool2.json $E/data/coaches.json /home/claude/foundation/raw_box /root/cfbd_pull $E/data/mu.json > /tmp/b_mu.log
python3 prep3.py $E > /tmp/b_prep3a.log          # first pass writes data.json that tpp reads
python3 tpp.py $E > /tmp/b_tpp.log               # transfer shares + coach seasons by playing time
python3 prep3.py $E > /tmp/b_prep3.log           # official grades
rm -rf /tmp/p15 && mkdir -p /tmp/p15/f /tmp/p15/cp
CMIN=15 OUT=/tmp/p15/ python3 prep3.py $E > /tmp/b_p15.log      # provisional coaches (15-39 graded players)
python3 "$R/provisional.py" $C/data.json /tmp/p15/data.json > /tmp/b_prov.log
python3 pred.py $E > /tmp/b_pred.log
python3 tags.py $E > /tmp/b_tags.log
python3 nfl.py > /tmp/b_nfl.log
python3 roster.py $E > /tmp/b_roster.log
python3 rising.py $E > /tmp/b_rising.log

# site files
mkdir -p "$SITE/f" "$SITE/cp"
for f in an2 data dp4 juco lb nfl pred search stay3 tags tr; do cp "$C/$f.json" "$SITE/$f.json"; done
# The 2026 season snapshot (coach rising list and hire-fit cards) is labeled "through Nov. 29" on the site. It stays as
# published unless REFRESH_SEASON=1, which also needs those date labels in index.html updated (JC decision, Dec. 22).
if [ "${REFRESH_SEASON:-0}" = "1" ]; then cp "$C/rising.json" "$SITE/rising.json"; fi
cp -r "$C/f/." "$SITE/f/"
rm -f "$SITE"/cp/*.json; cp "$C"/cp/*.json "$SITE/cp/"
for f in /tmp/p15/cp/*.json; do b=$(basename "$f"); [ -e "$SITE/cp/$b" ] || cp "$f" "$SITE/cp/"; done
python3 "$R/studies.py" $E "$SITE" > /tmp/b_studies.log
python3 "$R/coverage.py" $E "$SITE" > /tmp/b_coverage.log
python3 "$R/playoff.py" $E/data /root/cfbd_pull /home/claude/foundation/raw_box "$SITE/data.json" "$SITE/playoff.json" > /tmp/b_playoff.log
# Hire-fit grades: same 2026 season snapshot rule as rising.json above.
if [ "${REFRESH_SEASON:-0}" = "1" ]; then
  python3 "$R/hire_evidence.py" "$SITE" > /tmp/b_hev.log
  python3 "$R/hire_fit_grades.py" "$SITE" > /tmp/b_hfg.log
fi
python3 "$R/apply_hires.py" "$SITE" > /tmp/b_hires.log          # must stay last: current head coaches from hires.json
python3 "$R/prev_version.py" "$SITE" > /tmp/b_prev.log            # previous-version letters on cards (adds fields only)
python3 "$REPO/engine/bootstrap/split_players.py" "$SITE" > /tmp/b_split.log   # player records to players.json (must stay last)
python3 "$REPO/engine/bootstrap/seo_pages.py" "$SITE" > /tmp/b_seo.log   # crawlable summary pages + sitemap (noindex until PUBLIC=1)
python3 "$REPO/engine/bootstrap/privatize.py" "$SITE" > /tmp/b_priv.log  # player-level files -> encrypted site/_private shards (must stay last; needs ~/vetted_data_key.txt)
# every built site file must be committable (a *key* rule once hid Brent Key's pages)
IGN=$(cd "$SITE" && find . -type f | sed 's#^\./#site/#' | (cd "$REPO" && git check-ignore --no-index --stdin) || true)
[ -z "$IGN" ] || { echo "ERROR: built files ignored by .gitignore:"; echo "$IGN" | head; exit 1; }
echo "BUILD OK -> $SITE"
