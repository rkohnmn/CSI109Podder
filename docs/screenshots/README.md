# Project Screenshots Manifest

This directory contains curated, high-resolution showcase assets for the **CSI 109: Introduction to Data Science** repository at Muhlenberg College.

---

## Primary Portfolio Showcase (Curated Set)

| File | Module / Source | Primary Purpose | Technical Highlight |
| :--- | :--- | :--- | :--- |
| [`01-overview.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/01-overview.png) | `Lab02/simulate_station.py` | Automated weather telemetry simulation overview | PRNG seed reproducibility (`seed(67)`), automated temperature band classification, hazardous condition detection, and sensor bounds checking (`[-90.0°C, 60.0°C]`). |
| [`02-main-workflow.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/02-main-workflow.png) | `Lab02/advisory.py` | Core interactive fieldwork safety decision system | Multi-variable Boolean logic evaluating compound conditions (`(15°C ≤ temp ≤ 25°C) AND (wind < 10 km/h)` vs `(temp < 0°C) OR (wind > 20 km/h)`). |
| [`03-results.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/03-results.png) | `Lab02/validator.py` | Sensor data cleaning and anomaly validation pipeline | Data Science Lifecycle Step 2: Missing/null flag handling (`N/A`), physical anomaly and sensor spike filtering (`75.4°C`), and verified telemetry acceptance. |
| [`04-simulation-analysis.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/04-simulation-analysis.png) | `Lab03/tournamentTracker.py` & `Lab03/longestStreak.py` | Stochastic tournament tracking & streaming sequence analysis | Monte Carlo simulation tracking 10 players across 50 trials for high-score champions, paired with $O(N)$ single-pass monotonic streak analysis with sentinel termination (`-1`). |
| [`05-matrix-data-structures.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/05-matrix-data-structures.png) | `Practice4/symmetric_matrix.py`, `remove_duplicates.py`, `rotate_list.py` | 2D matrix tensor symmetry & sequence transformations | Nested indexing validating matrix symmetry ($M_{i,j} == M_{j,i}$), stable first-seen deduplication, and cyclic list rotation using slice operators (`[-k:] + [:-k]`). |
| [`06-computational-math.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/06-computational-math.png) | `Practice3/prime_check.py`, `fibonacci.py`, `temp_avg.py` | Computational number theory & streaming sensor statistics | Trial-division primality testing with early break optimization, iterative Fibonacci recurrence ($F_n = F_{n-1} + F_{n-2}$), and sentinel-driven streaming temperature averaging (`:.2f`). |
| [`07-hawaiian-pronouncer.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/07-hawaiian-pronouncer.png) | `Project 1/hawaiian_pronouncer.py` | Hawaiian phonetic pronunciation converter | Character-by-character lookahead parser handling Hawaiian vowel pairs, `w`-glides, and alphabet validation. |
| [`08-ufo-sightings-analysis.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/08-ufo-sightings-analysis.png) | `Project 2/analysis.py` | US UFO sightings per-capita analysis | Joins 80,332 sightings with state populations to compute per-100k rates and export `summary.csv`. |
| [`09-final-project-convergence.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/09-final-project-convergence.png) | `Final Project/life_expectancy_analysis.py` | Capstone global life expectancy convergence (2000–2024) | Demonstrates $\sigma$-convergence, regional trends, and log(GNI/capita) correlation ($r = 0.82$). |

### Supplementary / Archive Assets
- [`04-statistical-analysis.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/04-statistical-analysis.png): `Lab01/density.py` & `survey.py` (Empirical demographics & modulo clock arithmetic).
- [`05-computational-logic.png`](file:///c:/Users/RobTop/Downloads/CSI109/CSI109%20Work/docs/screenshots/05-computational-logic.png): `Practice2/quadrant.py` & `discount_calc.py` (2D Cartesian quadrant mapping & tiered customer discounts).

---

## Technical Specifications

- **Resolution & Viewport**: 1200 × 675 px (16:9 aspect ratio, optimized for GitHub desktop viewports, README rendering, and recruiter previews).
- **Format**: PNG (lossless compression, ~140–165 KB per asset).
- **Typography**: JetBrains Mono, Fira Code, system monospace font stack.
- **Theme**: Modern Dark Theme with GitHub-aligned palette (`#0d1117`, `#161b22`, `#30363d`, `#58a6ff`, `#3fb950`, `#ff7b72`, `#d29922`, `#bc8cff`, `#56d4dd`).

---

## Synthetic & Demo State Parameters

All captured outputs derive directly from actual execution runs of the scripts:
- **Lab 02 Telemetry**: Seed 67 yielding simulated temperature `-6.0°C` and wind `7 km/h`.
- **Lab 02 Validator**: Clean boundary testing with sentinel string `"N/A"`, extreme spike `75.4°C`, and valid measurement `21.8°C`.
- **Lab 03 Tournament**: 10 competitors across 5 trials each (`1..1000` points) with deterministic peak score tracking.
- **Lab 03 Stream Streak**: Input stream `[2, 5, 8, 3, 4, 7, 9, 12, -1]` detecting peak consecutive run length of 5.
- **Practice 04 Matrix**: 3×3 integer tensor `[[1, 2, 3], [2, 4, 5], [3, 5, 6]]` verifying symmetry $M = M^T$.
- **Practice 04 Slices**: List `[1, 2, 2, 3, 4, 4, 4, 5]` deduplicating to `[1, 2, 3, 4, 5]`; right-shift rotation by $k=2$.
- **Practice 03 Streams**: Prime validation for $p=29$, Fibonacci series $N=10$, and streaming temperatures `[68.5, 72.0, 70.5]` yielding mean `70.33`.

---

## Reproduction & Regeneration Instructions

To regenerate all screenshots cleanly:

1. Ensure Google Chrome or Microsoft Edge is installed.
2. Run the generator script using Python 3.10+:
   ```powershell
   python scripts/generate_screenshots.py
   ```
3. Output images will update cleanly in `docs/screenshots/`.
