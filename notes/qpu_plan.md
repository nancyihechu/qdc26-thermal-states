# QPU plan: Parts 2.14, 3.5/3.6, 4.7

Status: **plan only. Nothing has been submitted.** Written 2026-11-12, using ibm_boston calibration from
2026-11-12 09:16 (US Central). Everything below comes from read-only steps: transpiling against the live
target and reading calibration data. Neither uses any QPU time.
Raw numbers: `evidence/qpu_plan_timing_calibration_2026-11-12.json`, `evidence/qpu_plan_layout_search_2026-11-12.json`.

## 1. Summary

| | Jobs | Executions | Est. QPU time |
|---|---:|---:|---:|
| Pilot (1 Part 2 job, calibrates the estimate) | 1 | 6,400 | ~4 s |
| Part 2.14 | 64 | 409,600 | ~242 s |
| Part 3.5 + 3.6 (ZNE p = 0, 0.25, 0.5) | 16 | 307,200 | ~137 s |
| Part 4.7 (ZNE p = 0, 0.25, 0.5) | 8 | 153,600 | ~68 s |
| **Total** | **89** | **876,800** | **~7.5 min** (quick formula: ~8.0 min) |

This fits the organizers' ~10 min estimate, with ~2.5 min to spare. It is far below the 30 min priority threshold.

**Two calibration problems change the layouts. Both default layouts are unusable today:**
- (2,2) default: physical qubit 58 (System 7) has a **47.6 % readout error**. Recommend a mirrored placement
  that has no flagged problems.
- (3,3) default: three `rzz` couplers are marked **error = 1.0**, plus the q58 readout and an uncalibrated q10.
  Every one of the 8 possible (3,3) placements has at least one bad element. Recommend the least-damaged
  placement, and recheck the calibration right before Part 4.7.

## 2. Job list

All jobs use 64 shots. Each sweep has 5 initial states x 10 twirls x 2 readout bases = 100 entries per template.
One job = one algorithmic randomization (fresh bath frequencies and couplings) for one (beta, N_resets).
Each noise level is one template in the job, so a job's circuit count is 100 x (number of noise levels).

| Part | beta | N_resets | Randomizations (= jobs) | Templates/job | Circuits (sweep entries)/job | Executions/job | Duration/circuit | Est. s/job | Est. s total |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2.14 | 0.25, 100 | 0 | 2 x 8 = 16 | 1 | 100 | 6,400 | 5.4 us | 3.65 | 58.4 |
| 2.14 | 0.25, 100 | 1 | 16 | 1 | 100 | 6,400 | 11.3 us | 3.69 | 59.0 |
| 2.14 | 0.25, 100 | 3 | 16 | 1 | 100 | 6,400 | 27.5 us | 3.79 | 60.6 |
| 2.14 | 0.25, 100 | 7 | 16 | 1 | 100 | 6,400 | 59.9 us | 4.00 | 64.0 |
| 3.5 / 3.6 | 100 / 0.25 | 7 | 2 x 8 = 16 | 3 (lambda 1, 1.5, 2) | 300 | 19,200 | 59.9 / 89.1 / 116.5 us | 8.54 | 136.7 |
| 4.7 (67 qubits) | 100 | 7 | 8 | 3 (lambda 1, 1.5, 2) | 300 | 19,200 | 58.2 / 90.2 / 116.6 us | 8.54 | 68.3 |

- 2.14 needs all eight (beta, N_resets) points. The grader reads every one of them, so no Part 2 job can be dropped.
- The N_resets = 0 points cost about 1 min in total for a value that is 0 by construction. They are kept because they are graded.
- Client-side build time, which is not QPU time: about 3-8 s per small job and about 80 s per 67-qubit job
  (3 templates), so roughly 11 min of local CPU time before the Part 4 jobs are all queued.

## 3. How the QPU time was estimated

Method from the challenge cheat sheet (Budgeting QPU time):

usage per job ~ **2 s fixed overhead + executions x (rep_delay + reset + circuit duration)**

- `rep_delay` = backend default **250 us**. It dominates, because the circuits are only 5-170 us long.
- Reset at the start of each shot = **2.2 us** (`target["reset"]`).
- Circuit duration = `estimate_duration(target)` on the **real scheduled templates**. These were built with the
  notebook's own `generate_gibbs_circuit`: same compile, twirl boxing, post-selection checks and DD as at submission.
- Executions = shots x sweep entries x templates.
- Cross-check: the cheat sheet's quick formula, `2 + 0.00035 x executions` per job, gives 480 s (8.0 min) in total.

Uncertainty: the formula does not model Executor/samplex overhead per sweep entry, or extra time for the
mid-circuit resets and the `xslow` post-selection checks. Real usage could be 1.5-2x higher (11-15 min).
That is why the plan starts with a pilot.

**Pilot first:** submit one Part 2 job (beta = 100, N_resets = 7, random_0; ~4 s estimated), then read `job.usage()`.
- If actual/estimate is under 1.3x, proceed as planned.
- If it is higher, rescale the whole table and decide before going on. Fallbacks, cheapest first:
  - N_RANDOMIZATIONS 8 -> 6 for Part 2 only (saves ~60 s);
  - N_TWIRLS 10 -> 8 for everything (saves ~20 %);
  - lower `rep_delay` (saves the most, but raises state-preparation error; not recommended).
- The pilot uses the same seed as the real random_0, so its ~4 s is duplicated later. Alternatively it can count as that randomization.

## 4. ZNE_NOISE_AMP (Part 3) and LARGE_NOISE_AMP (Part 4)

**Recommendation: `[0.0, 0.25, 0.5]` (lambda = 1, 1.5, 2) for both.**

| Option | lambda | Error-bar factor on the intercept (shot noise only) | Extra QPU vs A | Risk |
|---|---|---:|---:|---|
| **A [0, 0.25, 0.5]** | 1, 1.5, 2 | 2.20 x | 0 | Short lever arm, so larger error bar |
| B [0, 0.5, 1.0] | 1, 2, 3 | 1.53 x | +8 s (Part 3) | lambda = 3 triples every 2q gate (5,040 vs 1,680 in the small circuit); curvature biases a straight-line fit |
| C [0, 0.25, 0.5, 0.75] | 1, 1.5, 2, 2.5 | 1.64 x | +61 s (Parts 3+4) | 4 points: can see curvature, but the graded fit stays linear |

(Factor = sqrt(1/n + mean(lambda)^2 / sum((lambda - mean)^2)) for a least-squares intercept with equal errors per point.)

The tradeoff:
- Wider spacing gives a smaller statistical error bar on the zero-noise value.
- But it pushes the circuits deeper into the regime where the energy no longer falls linearly with noise, and the
  linear fit then **biases** the answer. With 385 two-qubit layers at lambda = 1, the circuit is already noisy;
  lambda = 3 means about 1,150 layers.
- Fewer post-selected shots survive at high lambda, especially on 67 qubits, which inflates the error at the far points.
- perform_zne's error bar is the spread of intercepts across the 8 randomizations, which is mostly algorithmic
  randomness that ZNE does not amplify. So option A's larger shot-noise factor costs less than it looks.

A is the notebook's own suggestion, the cheapest option, and the safest for linearity. C is the upgrade if the
pilot shows usage below the estimate: about +1 min, and it gives a curvature check.

## 5. Calibration recheck and layout recommendation

Snapshot: ibm_boston, 2026-11-12 09:16. No qubits or gates are flagged faulty, but several are effectively unusable.

### 5.1 How layouts were compared
- I generated every placement of the lattice on the chip (shifts, plus left/right and up/down mirror images).
  A placement is only valid if every two-qubit gate the circuit uses lands on a real coupler.
  - (2,2): 36 valid placements.
  - (3,3): 8 valid placements.
- Score = log of the expected success probability:
  - sum over two-qubit gates of count x log(1 - error), with gate counts from the real 7-reset template;
  - plus log(1 - 2 x readout error) for **System** qubits only. Twirled readout shrinks <Z> by (1 - 2e), and bath
    readout does not enter E/N_S.
  - Unusable items get a capped penalty.
- I also flagged any qubit with T1 or T2 below 40 us (circuits are 60-120 us long) and any qubit without calibration data.
- This score is a crude proxy. It ignores crosstalk, leakage and single-qubit errors.

### 5.2 (2,2): Parts 2.14 and 3 -> **shift**

| Layout | Score | Problems |
|---|---:|---|
| Default `[38,39,48,...]` | unusable | q58 (System 7) readout error **47.6 %**: its signal is reduced by about 20x, which corrupts 4 bonds and 2 field terms |
| **Recommended**: mirrored left/right, moved to the top-right of the chip | -3.09 | **none flagged** |
| Highest score (mirrored, lower on the chip) | -2.84 | q107 T2 = 26 us (a bath qubit), short against a 60-117 us circuit |

Recommended (2,2) layout, System 0-11 then bath 12-23:
`[18, 17, 32, 30, 28, 26, 39, 38, 54, 52, 50, 48] + [11, 7, 31, 29, 27, 25, 33, 49, 55, 53, 51, 47]`

### 5.3 (3,3): Part 4.7 -> **shift, and recheck before running**

Physical qubit 85 is in all 8 placements: T1 = 11 us, readout 18 %, CZ errors of 8-18 % to its neighbours.
There is no clean (3,3) placement today.

| Layout | Problems (main ones) |
|---|---|
| Default `[2,4,6,...]` | `rzz` 3-16, 77-85, 79-93 **error 1.0**; q58 readout 47.6 % (System 26); q10 no T1/T2 data; cz 8-9 13 %; q2 T1 16 us |
| Best score: mirrored up/down | q58 dead readout (System 26) **and** the q85 triangle damage: two independent problem spots |
| **Recommended**: mirrored left/right, moved lower | one dead `rzz` (77-85), q85 triangle damage; **all 36 System readouts usable** (worst q104, 10 %) |

Why I am overriding the score here:
- In the recommended placement, the dead `rzz` and the bad CZs are all on bath qubit 44 (= q85). That bath qubit
  is the go-between for one triangle (System 8, 12, 13) and is System 8's bath coupling. The damage stays in one region.
- In the top-scoring placement, a dead System readout (q58) comes on top of the same kind of q85 damage.
  That readout biases the energy directly, and ZNE cannot remove it because readout noise is not amplified.
- The score's ranking of these two depends on my arbitrary penalty cap, so the physics argument decides.

Recommended (3,3) layout, System 0-35 then bath 36-66:
`[74,72,70,68,66,64, 79,78,77, 92,90,88,86,84,82, 98,97,96, 114,112,110,108,106,104, 119,118,117, 132,130,128,126,124,122, 138,137,136]`
`+ [75,71,69,67,65,63, 73,89,85, 93,91,87,83,81, 111,103, 115,113,109,107,105, 133,131,129,127,125,123,121, 151,147,143]`

**Before Part 4.7:** rerun this calibration check. ibm_boston recalibrates regularly, and q58/q85 may recover.
If a clean placement appears, use it.

### 5.4 Pre-flight for any layout change (no QPU)
1. Put the same new layout in **both** `hardware_layouts` cells (Part 2.5 cell 40 and Part 4.1 cell 149).
2. Rebuild the 7-reset template:
   - two-qubit depth must still be 385;
   - no SWAPs;
   - every gate must be in the target, with no rzz angle outside [0, pi/2].
3. Rerun `tests/` (the layout checks read `evidence/ibm_boston_coupling_map.json`; add the new layouts there).
4. Record the choice in `notes/decisions.md`.

## 6. Run order (each step needs Nancy's explicit yes)

1. Layout pre-flight (section 5.4). No QPU.
2. **Pilot**: 1 job, ~4 s. Log the job ID in `evidence/job_log.csv` immediately, then compare `job.usage()` with 4.0 s.
3. **Part 2.14**: 64 jobs, ~4 min. `RUN_QPU_SMALL = True` for one run of cell 98, then back to False.
4. **Part 3**: set `ZNE_NOISE_AMP`. 16 jobs, ~2.3 min. `RUN_QPU_MITIGATION = True` once, then back to False.
5. Recheck calibration -> choose the (3,3) layout -> pre-flight -> set `LARGE_NOISE_AMP`.
6. **Part 4.7**: 8 jobs, ~1.1 min. `RUN_QPU_LARGE = True` once, then back to False.
7. After each step: log every job ID with `job.usage()`, retrieve (never resubmit), and keep a running total against the 10 min estimate.

Note: `submit_to_QPU` writes the job-ID YAML only after the whole loop finishes. The IDs are also printed as each
job is submitted, so copy them into `evidence/job_log.csv` from that output if a run is interrupted.
