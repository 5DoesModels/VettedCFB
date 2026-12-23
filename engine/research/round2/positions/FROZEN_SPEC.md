# Frozen before confirmation (Dec. 23, 2026). Written after the development analysis, before any 2013+ class was scored.

Chosen on development folds (2002-2012) only:
- Expectation: pooled rating curve with position x star factor and level factor (v1.6 structure), fitted on 2002-2012.
  Position-specific rating curves rejected (worse validation deviance for points and drafted).
- Position measure: actual / expected ratio per coach-position, credited by playing-time share. Headline outcome:
  drafted players vs expected drafted; secondary: draft points vs expected. Round score dropped (lowest reliability).
- Interval: scaled-Poisson 95% interval, k = sum(w^2 v_i) / sum(w e_i), v_i = phi_g e_i (points) or e_i(1-e_i) (drafted);
  ratio interval = k/E x Garwood(A/k).
- Best forecast of a coach's future result at a position: his overall development (hierarchical model with the
  position deviation at its estimate, which is 0 at the 9-position level).

Claims to confirm once on A (2013-2016) and B (2017-2020; 2017-2018 also separately; timing shares from dev):
1. At the 9-position level, P3 hierarchical gain = P1 overall gain (within bootstrap interval); P2 position-only gain's
   interval includes 0 or is far below P1; P4 raw position measure loses to the average.
2. At the offense/defense level, P3 does not beat P1 by more than its interval.
3. Between-coach SD by position estimated inside each window: reliability at 20 players < 0.5 at every position.
4. Shuffled-label coverage of the interval >= 95%; real share of units excluding 1 close to the shuffled rate.
