# Pre-registered analysis plan, methodology research round 2 (Dec. 23, 2026)

Written before any new result is examined. Any deviation is reported as a deviation.

## Data splits (signing classes)
- **Development (all model choices):** 2002–2012. Choices are made by rolling-origin chronological validation inside this range only:
  - fit 2002–2006, validate 2007–2008
  - fit 2002–2008, validate 2009–2010
  - fit 2002–2010, validate 2011–2012
- **Confirmation A, 2013–2016, used once.** Note: these classes were part of the Dec. 23 coach-metric test (2013–2018). They were never used to choose any expectation-model setting, so they still serve as a confirmation for player-level calibration, but coach-level results there are labeled "previously examined".
- **Confirmation B, 2017–2020, used once, never examined for these questions.** Classes 2019–2020 are not fully mature (6–7 draft years). Use the timing curves fitted on development classes only, and report 2017–2018 separately.
- Nothing is fitted on confirmation data. Each confirmation set is scored once, after the specification is frozen in writing. If a confirmation result is bad, it is reported and is not re-tuned on.

## Questions
1. **Player expectations.** Candidates:
   - the current star × rating-band buckets
   - 5-star rating bands
   - a continuous rating (spline or monotone)
   - ratings normalized within signing year (percentile or rank)
   - position-specific curves
   - separate models for high school, prep school and JUCO recruits
2. **Transfers.** Do portal transfers need their own expectation (e.g., the level of their first school, or college production before transferring)? Or does the playing-time credit split already handle them?
3. **Position evaluations.** Can stronger shrinkage, hierarchical models (position within coach), position-specific expectations or more history make position measures reliable? What should be shown, and with what uncertainty?
4. **Other flaws.** Where does the formula reward recruiting rather than development, assign credit wrongly, penalize circumstances outside a coach's control, or overstate confidence for small samples?

## Measures (fixed now)
- **Player level:**
  - Poisson deviance and mean squared error of draft points
  - calibration (actual ÷ expected with 95% interval) by stars, rating fifth, recruit type, position, level and class year
  - calibration slope
- **Coach and program level:**
  - chronological persistence (correlation, with paired bootstrap 95% interval)
  - standardized leave-one-out forecast error
  - split-half reliability
  - letter-change counts
- **Uncertainty:** every coach and position estimate gets an interval (bootstrap over players, or the empirical-Bayes posterior).

## Decision rules (fixed now)
A change is recommended only if all three hold:
1. It improves the mean development-fold measure.
2. It does not worsen any calibration group beyond its 95% interval.
3. Confirmation A and B do not contradict it.

Ties go to the simpler model. A grade or letter is published only where reliability supports it. The working threshold is a split-half or chronological reliability of at least 0.5 for letters. Below that, show statistics with intervals and no letter.

## Attribution language
Development measures are observed outcomes relative to expectation. They are not proof that the head coach caused them: assistants, strength staff, program resources, scheme, competition, injuries and selection all contribute. The site must say so where grades appear.
