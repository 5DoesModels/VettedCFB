set -e
E=/home/claude/vetted-cfb/engine
cd $E && python3 model2.py > /tmp/b_model2.log
cd /home/claude/concept
python3 /home/claude/vettedcfb/engine/research/moveup_credit.py $E/data/pool2.json $E/data/coaches.json /home/claude/foundation/raw_box /root/cfbd_pull $E/data/mu.json > /tmp/b_mu.log
python3 prep3.py $E > /tmp/b_prep3a.log
python3 tpp.py $E > /tmp/b_tpp.log
python3 prep3.py $E > /tmp/b_prep3.log
python3 pred.py $E > /tmp/b_pred.log
python3 tags.py $E > /tmp/b_tags.log
python3 nfl.py > /tmp/b_nfl.log
python3 roster.py $E > /tmp/b_roster.log
python3 rising.py $E > /tmp/b_rising.log
echo BUILD OK
