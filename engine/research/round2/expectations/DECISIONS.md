# Operational choices made before any candidate result was seen
Written 2026-12-23T06:47:16Z. These fill gaps in reports/prereg-dec23.md; they are not changes to it.
1. Population: every pool2 player (fitting population of the current model); FBS-only reported as a sensitivity.
2. Primary scoring is class-normalized: each validated class is scaled to its own actual total, exactly as production's class factor does. This measures the within-class allocation, the only thing that changes program grades. Raw (unscaled) scores reported as secondary.
3. Poisson deviance = 2*mean(y*log(y/mu)-(y-mu)); MSE on draft points. Fold means averaged over the 3 folds; differences vs. current with 95% intervals from 2,000 paired bootstrap resamples of players within each fold.
4. Calibration slope = b in Poisson GLM y ~ a + b*log(pred). Calibration tables on the pooled 2007-2012 validation predictions; ratio = actual/expected with player-bootstrap 95% interval.
5. "Worsens a calibration group beyond its 95% interval": |log r_new| - |log r_cur| > half-width of the 95% interval of log r_cur. Groups: stars, rating fifth, recruit type, position group, level (Power/G5/non-FBS), class year.
6. Power = SEC, Big Ten, Big 12, ACC, Pac-10/12 (thru 2023), Big East (thru 2012), Notre Dame; level from signing school and class year in coaches.json; missing = non-FBS.
