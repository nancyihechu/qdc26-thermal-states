# Panel summary: QDC 2026 Track B, thermal states (Nancy Ihechu, team Quantum_Tigers)

**Result: 93.64 / 100.** All 65 points without a QPU (Parts 1.2 to 4.2) scored in full. QPU used: **766 s (12.8 min)** on
ibm_boston (Heron r3). That is over the organizers' ~10 min guide and well under the 30 min threshold. Every job ID and its
billed usage is in `evidence/job_log.csv`.

## What we did
- **Algorithm:** we prepare Gibbs states of a frustrated kagome spin model by coupling a System register to a bath that is
  reset every cycle, with randomized bath frequencies and jump operators. We used second-order Trotter steps built from
  rzz, measured in two bases (Z, X), and twirled both the gates and the readout.
- **Small scale (2,2), 24 qubits:**
  - 2.14 (no mitigation): cold and warm bath, resets 0/1/3/7.
  - 3.5/3.6: the same experiment with post-selection and linear ZNE (noise amplification lambda = 1, 1.5, 2).
- **Large scale (3,3), 67 qubits:** 4.7, cold bath, 7 resets, same pipeline.
- **Execution:**
  - Every run went in Batch mode, because queue wait was our real constraint: 64 jobs ran in 11.6 min of wall time.
  - A 4 s pilot checked our cost estimate first: 4 s billed vs 4.0 s estimated.
- **Final mitigation pipeline, fixed in advance (16:12):** post-selection, then M3 readout correction, then linear ZNE.
  - We fixed it before the 4.7 data and the M3 calibrations arrived, and graded it once per part, whatever the score.
  - We kept the versions without M3 as evidence. Cell 171 was deliberately never graded.

## What we found (energy per System site, E/N_S)
| Part | Raw | + post-selection | + M3 | ZNE (final) | Reference | Score |
|---|---|---|---|---|---|---:|
| 2.14 (raw, clean rerun) | beta=100, r7: -0.777 | n/a (Part 2 is unmitigated) | n/a | n/a | -0.990 (noiseless) | 8.49 raw / 8.73 kept* |
| 3.5, beta=100 | ZNE -0.880 | ZNE -0.914 +/- 0.020 | | **-0.930 +/- 0.020** | -0.990 | 4.82 / 5 |
| 3.6, beta=0.25 | ZNE -0.546 | ZNE -0.575 +/- 0.064 | | **-0.586 +/- 0.065** | -0.607 | 4.98 / 5 |
| 4.7, beta=100, 67 q | ZNE -0.733 | ZNE -0.810 +/- 0.014 | | **-0.829 +/- 0.015** | -1.4 (QMC) | 10.11 / 15 |

- **Each step helps, and post-selection helps most.**
  - Post-selection moves the result by 0.03 to 0.08.
  - M3 moves it by 0.01 to 0.02.
  - The cost of post-selection grows with size: it keeps 78-81% of shots at 24 qubits but only 27.5 / 21.7 / 17.3% at
    67 qubits (lambda 1 / 1.5 / 2).
- **The q28 fault (case study in `notes/panel_prep.md`):**
  - Qubit 28's readout degraded to 24.7% during our first 2.14 run.
  - The reset-0 check caught it: there, every site should read |<Z>| = 1, but site 4 read 0.41.
  - ZNE cannot fix readout errors, because it folds gates, not measurements. We reran on a clean layout: raw score
    8.14 to 8.49.
  - We kept the faulty run as evidence.
- **Choosing the 4.7 layout:** we scored only the gates the circuit actually uses. The chosen layout (flip_y, dy=10) was the
  only placement with no dead gate in use.
- **The 4.7 gap to the reference:**
  - The 0.57 gap to -1.4 is bias, not noise: the error bar is +/-0.015.
  - The reference is the exact thermal value, so the gap includes the algorithm's own fixed-point error plus hardware
    noise that linear ZNE does not remove at this depth (385 two-qubit layers, up to 846 at lambda=2).

\* **2.14 disclosure:** an earlier 2.14 best-file grading (8.73) used post-selected energies. The notebook places
post-selection in the Part 3 mitigation chain. The server keeps the best score, so regrading cannot withdraw it.
Our raw scores are 8.14 (first run) and 8.49 (clean rerun). Disclosure to the organizers: see `notes/decisions.md`.

## What we'd do differently
1. **Read the rules on grader inputs before the first grading call.** The 2.14 post-selection slip came from grading
   before reading cell 11, which says Part 2 is without mitigation.
2. **Take the M3 calibration in the same Batch as the data.** The (2,2) calibration ran 3.5 h after the Part 3 data,
   so readout drift may have weakened its correction. The (3,3) calibration ran 10 min before its data.
3. **Run the reset-0 readout check automatically on the first jobs of each batch,** not after the whole batch. That
   would have caught q28 about 10 min into the run instead of after it.
4. **Recheck the calibration closer to submission, and compare layouts on the gates actually used.** Calibrations
   changed three times in 5 hours (q58 at 47.6%, then recovered; then q28 failed).
5. **Spend more QPU on lower bias, not on lower variance.** More randomizations (about 176 s) would only shrink the 4.7
   error bar by about 1/sqrt(2). Better uses would be:
   - exponential or Richardson ZNE with more noise levels;
   - a shallower Trotter or reset schedule;
   - error-detection-aware layouts that keep more shots at 67 qubits.

Evidence: `evidence/` (grader outputs, calibration checks, pre-flights, M3 calibrations, job log),
`notes/decisions.md` (every choice, time-stamped), `notes/concepts.md` (plain-language explanations).
