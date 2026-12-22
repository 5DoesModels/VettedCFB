# Refreshed data, Dec. 22, 2026: what would change on the site

Prepared for JC's approval. **Not deployed.** Branch `fix/accuracy-dec22`.

## Summary
- **Overall letters:** 0 changes (127 programs, 349 coaches, 56 provisional coaches).
- **Coach scores:** 84 coaches move, almost all by 0.1–0.4 points. The largest moves: Tony Levine +1.3, Bobby Wilder +1.2, Ricky Rahne −1.0.
- **Part letters (development, lift, retention):** 13 coaches. Listed below.
- **Position letters:** 12 changes across 11 coaches. Listed below.
- **Programs:** 9 move by at most 0.014 draft points per player; no letters change.
- **Held as published:** the 2026 season snapshot (coach rising list, hire-fit cards), because the site labels it "through Nov. 29".

## Where the changes come from
1. **Old Dominion fix (verified error):** ODU's 2020 class was credited to Bobby Wilder, who resigned Dec. 2, 2019. Ricky Rahne was hired Dec. 9, 2019, and ODU canceled the 2020 season. Those 16 players' credit now goes to Rahne. A canceled season counts as zero playing time. Sources: `engine/fixes/verified_dec22.json`.
   - Only Wilder and Rahne have players whose credit moved. Other coaches shift 0.1–0.2 points because scores are ranked against each other.
2. **Source updates since Dec. 16** (CollegeFootballData and nflverse): recruit name fixes (e.g. Judah Davis → J.D. Davis), about 180 more portal entries, NFL career-stat updates and 2026 game data. No player's draft facts are wrong (all 4,944 picks match the NFL draft list).
3. **Checked, no change needed:**
   - Paul Petrino coached Idaho 2013–2021, so his 2018-class credit is correct; our coach list simply stops when Idaho left FBS.
   - Zach Tom was pick #140 in 2022; the NFL data file has the wrong name.
4. **Bowl interim coaches now in the data, verified:** Andy Avalos (TCU), Walt Bell (Western Michigan), Rick Stockstill (Florida State). Their coach pages would add "also coached part of the 2026 season at …".

## Part-letter changes
(dev = Development; lift = "Above his school's norm"; ret = player retention)
| Coach | Change |
|---|---|
| Tony Levine | lift C→C+ |
| Bobby Wilder | dev D→D+ |
| Frank Wilson | dev C+→C |
| Bo Pelini | lift B→B- |
| Chad Lunsford | lift A+→A |
| Manny Diaz | lift C+→C |
| Mike London | lift A→A+ |
| Mike Sanford Sr. | dev C-→C |
| Ryan Silverfield | lift B-→B |
| Tom Allen | dev D+→D |
| Butch Davis | ret D-→D |
| Scott Satterfield | ret D→D- |
| Lloyd Carr | lift C+→C |

## Position-letter changes
| Coach | Position | Change | Cause |
|---|---|---|---|
| Ricky Rahne | Edge | none → D | ODU fix (now has enough edge players to be ranked) |
| Ricky Rahne | DB | C+ → C | ODU fix |
| Bobby Wilder | Edge | C- → C | ODU fix |
| Jim Mora | Edge | A+ → A | ODU fix ripple (one more coach ranked at edge) |
| Bryant Vincent | Edge | D+ → C- | ODU fix ripple |
| Danny Hope | Edge | D → D+ | ODU fix ripple |
| Chris Ault | DB | C → C+ | ODU fix ripple |
| Randy Edsall | QB | D+ → D | ODU fix ripple |
| Randy Edsall | TE | C- → D+ | ODU fix ripple |
| Blake Anderson | TE | D+ → C- | ODU fix ripple |
| Dave Wannstedt | WR | B+ → A- | source updates |
| Mike Gundy | WR | A- → B+ | source updates |

## Every coach whose score, letters or credit changed
| Coach | Letter | Score | Part letters changed | Players with credit moved | Examples |
|---|---|---|---|---|---|
| Tony Levine | C | 49.3 → 50.6 | lift C→C+ | 0 | – |
| Bobby Wilder | D- | 13.4 → 14.6 | dev D→D+ | 16 | Adrian Spellman (Old Dominion 2020) 1→0; K'Ron Ferrell (Old Dominion 2020) 1→0; Talyn Hunter (Old Dominion 2020) 0.33→0; Larry Hawkins (Old Dominion 2020) 0.25→0 |
| Ricky Rahne | C | 50.2 → 49.2 | – | 16 | Adrian Spellman (Old Dominion 2020) 0→1; K'Ron Ferrell (Old Dominion 2020) 0→1; Talyn Hunter (Old Dominion 2020) 0.67→1; Larry Hawkins (Old Dominion 2020) 0.75→1 |
| Bob Diaco | D | 20.8 → 20.4 | – | 0 | – |
| Frank Wilson | C | 46.7 → 46.4 | dev C+→C | 0 | – |
| Charlie Strong | C | 49.5 → 49.7 | – | 0 | – |
| DeWayne Walker | D+ | 26.3 → 26.5 | – | 0 | – |
| Houston Nutt | C | 54.2 → 54.4 | – | 0 | – |
| Matt Viator | D- | 16.0 → 15.8 | – | 0 | – |
| Paul Pasqualoni | C | 54.4 → 54.6 | – | 0 | – |
| Rick Neuheisel | C+ | 57.1 → 57.3 | – | 0 | – |
| Shane Montgomery | C- | 33.8 → 33.6 | – | 0 | – |
| Ted Roof | D+ | 26.1 → 25.9 | – | 0 | – |
| Bill O'Brien | B | 69.6 → 69.5 | – | 1 | Daveon Crouch (Boston College 2022) 0→0.76 |
| Bill Snyder | C | 45.9 → 45.8 | – | 0 | – |
| Bill Stewart | B | 71.4 → 71.5 | – | 0 | – |
| Bo Pelini | B+ | 79.3 → 79.2 | lift B→B- | 0 | – |
| Bob Davie | D- | 14.5 → 14.4 | – | 0 | – |
| Brady Hoke | C | 46.1 → 46.2 | – | 0 | – |
| Brent Pry | C+ | 57.3 → 57.4 | – | 0 | – |
| Bronco Mendenhall | C- | 42.3 → 42.2 | – | 0 | – |
| Carl Pelini | D+ | 31.4 → 31.3 | – | 0 | – |
| Chad Lunsford | C- | 35.0 → 34.9 | lift A+→A | 0 | – |
| Chris Scelfo | D+ | 32.6 → 32.7 | – | 0 | – |
| Chuck Martin | C- | 34.6 → 34.7 | – | 0 | – |
| Don Treadwell | D+ | 29.5 → 29.4 | – | 0 | – |
| Frank Spaziani | C | 48.1 → 48.2 | – | 0 | – |
| Jay Norvell | C | 44.8 → 44.9 | – | 0 | – |
| Jeff Genyk | D | 23.9 → 24.0 | – | 0 | – |
| Jim McElwain | C | 52.1 → 52.2 | – | 0 | – |
| Jim Mora | B | 69.3 → 69.2 | – | 11 | Remon Young (UConn 2020) 0→1; Marques Alexander (UConn 2020) 0→1; Jonathan Senecal (UConn 2020) 0→1; Zack Early (UConn 2020) 0→1 |
| Joey McGuire | A | 88.9 → 88.8 | – | 0 | – |
| Jon Embree | C- | 34.7 → 34.6 | – | 0 | – |
| Jon Sumrall | B- | 64.8 → 64.7 | – | 0 | – |
| June Jones | C | 54.9 → 55.0 | – | 0 | – |
| K.C. Keeler | D+ | 32.3 → 32.2 | – | 0 | – |
| Kalani Sitake | C+ | 59.9 → 60.0 | – | 0 | – |
| Les Miles | A- | 84.3 → 84.2 | – | 0 | – |
| Manny Diaz | C+ | 59.7 → 59.6 | lift C+→C | 0 | – |
| Michael Haywood | D | 23.4 → 23.3 | – | 0 | – |
| Mike Houston | D+ | 32.4 → 32.3 | – | 0 | – |
| Mike London | D+ | 32.0 → 32.1 | lift A→A+ | 0 | – |
| Mike MacIntyre | C- | 39.2 → 39.1 | – | 1 | Deuce Blades ll (Florida International 2021) 0.6→0 |
| Mike Sanford Sr. | D+ | 30.8 → 30.9 | dev C-→C | 0 | – |
| Paul Chryst | B+ | 79.7 → 79.8 | – | 0 | – |
| Robb Akey | C- | 34.4 → 34.3 | – | 164 | Mike Lagrone (Idaho 2009) 0→1; Eric Greenwood (Idaho 2007) 0→1; Jeffrey Bediako (Idaho 2009) 0→1; Tracy Carter (Idaho 2009) 0→1 |
| Ryan Silverfield | C- | 38.8 → 38.9 | lift B-→B | 0 | – |
| Sean Kugler | D | 20.6 → 20.5 | – | 0 | – |
| Shawn Elliott | D | 21.0 → 20.9 | – | 0 | – |
| Sonny Lubick | C- | 39.5 → 39.4 | – | 0 | – |
| Todd Monken | D | 19.5 → 19.6 | – | 0 | – |
| Tom Allen | C | 43.8 → 43.7 | dev D+→D | 0 | – |
| Tom Amstutz | D+ | 29.8 → 29.9 | – | 0 | – |
| Tony Elliott | C- | 39.4 → 39.3 | – | 0 | – |
| Urban Meyer | A+ | 93.0 → 92.9 | – | 0 | – |
| Willie Fritz | C | 54.0 → 53.9 | – | 0 | – |
| Brent Key | B- | 68.4 → 68.4 | – | 85 | Ahmari Harvey (Georgia Tech 2021) 0→1.0; Clayton Powell-Lee (Georgia Tech 2022) 0→1; Kyle Efford (Georgia Tech 2022) 0→1; Zachary Tobe (Georgia Tech 2023) 0→1 |
| Butch Davis | B- | 65.4 → 65.4 | ret D-→D | 1 | Deuce Blades ll (Florida International 2021) 0.2→0 |
| Dabo Swinney | S | 98.5 → 98.5 | – | 2 | Judah Davis (Clemson 2015) 1→0; J.D. Davis (Clemson 2015) 0→1 |
| Darrell Dickey | D | 21.6 → 21.6 | – | 66 | Damion Nobles (North Texas 2003) 0→1; Arther McNac (North Texas 2003) 0→1; Ron Veal (North Texas 2002) 0→1; Arthur Stubblefield (North Texas 2005) 0→1 |
| David Bailiff | D+ | 31.1 → 31.1 | – | 1 | Zach Patt (Rice 2010) 1→0 |
| Doug Marrone | B | 70.3 → 70.3 | – | 2 | Keon Lyn (Syracuse 2010) 1→0; Keondrick Lyn (Syracuse 2010) 0→0.75 |
| Frank Solich | C- | 39.1 → 39.1 | – | 2 | Thad Ingol (Ohio 2010) 1→0; Thaddeus Ingol (Ohio 2010) 0→1 |
| James Franklin | A+ | 93.4 → 93.4 | – | 1 | Jordan Mayer (Penn State 2023) 1.0→0 |
| Jeff Hafley | C | 53.9 → 53.9 | – | 1 | Daveon Crouch (Boston College 2022) 0→0.24 |
| Kliff Kingsbury | C | 54.4 → 54.4 | – | 1 | Chris Knighton (Texas Tech 2009) 0.2→0 |
| Mario Cristobal | B+ | 80.3 → 80.3 | – | 2 | Dave Istanich (Florida International 2009) 1→0; David Istanich (Florida International 2009) 0→1 |
| Mike Leach | C+ | 61.6 → 61.6 | – | 2 | Christopher Knighton (Texas Tech 2009) 0→0.25; Chris Knighton (Texas Tech 2009) 0.2→0 |
| Pete Lembo | D+ | 33.0 → 33.0 | – | 2 | Jeff Garrett (Ball State 2010) 0→0.75; Jeffrey Garrett Jr. (Ball State 2010) 0.75→0 |
| Randy Edsall | C+ | 59.4 → 59.4 | – | 13 | Remon Young (UConn 2020) 1→0; Marques Alexander (UConn 2020) 1→0; Jonathan Senecal (UConn 2020) 1→0; Zack Early (UConn 2020) 1→0 |
| Rickey Bustle | D | 18.2 → 18.2 | – | 155 | Joseph Hadnot (Louisiana 2004) 0→1; Orkeys Auriene (Louisiana 2007) 0→1; Will Chance (Louisiana 2003) 0→1; Colin Windsor (Louisiana 2006) 0→1 |
| Scott Satterfield | B- | 62.9 → 62.9 | ret D→D- | 0 | – |
| Scott Shafer | C+ | 57.3 → 57.3 | – | 1 | Keondrick Lyn (Syracuse 2010) 0→0.25 |
| Stan Parrish | D+ | 27.6 → 27.6 | – | 2 | Jeff Garrett (Ball State 2010) 0→0.25; Jeffrey Garrett Jr. (Ball State 2010) 0.25→0 |
| Tommy Tuberville | C | 43.7 → 43.7 | – | 3 | Ben McRoy (Texas Tech 2010) 1→0; Christopher Knighton (Texas Tech 2009) 0→0.75; Chris Knighton (Texas Tech 2009) 0.6→0 |
| Biff Poggi | None | None → None | – | 71 | Freddie Felton (Charlotte 2021) 0→1; DJ Burgess (Charlotte 2022) 0→1; Emmanuel Balogun (Charlotte 2020) 0→1; Reggie Givhan (Charlotte 2022) 0→1 |
| Deion Sanders | C+ | 58.0 → 58.0 | – | 64 | Erik Olsen (Colorado 2021) 0→1; Luke Eckardt (Colorado 2021) 0→1; Justin Mayers (Colorado 2019) 0→1; Zephaniah Maea (Colorado 2021) 0→1 |
| Jeff Choate | C- | 36.0 → 36.0 | – | 41 | Davis Mallinger (Nevada 2021) 0→1; Dyson Frank (Nevada 2022) 0→1; Keenan Speer-Johnson (Nevada 2022) 0→1; KeeKee McQueen (Nevada 2022) 0→1 |
| Ken Niumatalolo | C | 55.0 → 55.0 | – | 20 | Jamale Carothers (Navy 2017) 0.89→0; Dalen Morris (Navy 2017) 0.75→0; Vincent Thomas (Navy 2018) 0.75→0; Jacob Busic (Navy 2019) 0.67→0 |
| Lloyd Carr | C | 49.4 → 49.4 | lift C+→C | 0 | – |
| Lou Spanos | None | None → None | – | 9 | Quay Evans (UConn 2020) 0.5→1; Brendan Heatherman (UConn 2020) 0.33→0.5; Pete Rooney (UConn 2018) 0.25→0.33; Jeff Woods (UConn 2019) 0.25→0.33 |
| Scotty Walden | C- | 35.7 → 35.7 | – | 10 | Jalen Rayam (UTEP 2018) 0.03→1; Hunter Rapolla (UTEP 2023) 0.29→1; Isaiah Wright (UTEP 2022) 0.33→1; Dorian Hopkins (UTEP 2019) 0.37→1 |
| Spencer Danielson | B | 74.4 → 74.4 | – | 45 | Milo Lopez (Boise State 2023) 0→1; Kivon Wright (Boise State 2022) 0→1; Taylor Marcum (Boise State 2022) 0→1; Cayden Dawson (Boise State 2023) 0→1 |
| Trent Dilfer | F | 9.4 → 9.4 | – | 19 | Jamarcus Jones (UAB 2023) 1.0→0; DJ Jones (UAB 2020) 0→1; Yusuf Terry (UAB 2019) 0→1; Octavius Brothers (UAB 2019) 0.17→1 |

| Program | Letter | Draft points per player |
|---|---|---|
| Boston College | A- | 1.802 → 1.794 |
| Colorado State | D+ | -0.512 → -0.513 |
| Florida International | D- | -0.794 → -0.791 |
| NC State | B+ | 1.301 → 1.307 |
| Oklahoma State | C | -0.116 → -0.115 |
| Penn State | A | 4.695 → 4.709 |
| Pittsburgh | B | 0.848 → 0.849 |
| Rice | D- | -0.776 → -0.777 |
| Texas Tech | C+ | 0.036 → 0.034 |
