# Panel prep: questions you should be able to answer

Fill in your own answers as you go. Short is better.

1. What state are you preparing, and why is it hard on a quantum computer?
2. What does the bath do, and why reset it every cycle?
3. Why randomise the bath frequencies and the jump operators?
4. Why is the noiseless steady state not the exact Gibbs state? (fixed-point error)
5. Why does a bigger bath converge faster?
6. Why second-order Trotter, and what is the angle convention?
7. How do you implement Y x X with only rzz?
8. Why measure in only two bases (Z and X) to get the energy?
9. What does Pauli twirling do, and what does it not do?
10. What is post-selection with xslow checks, and what does it cost you (discarded shots)?
11. How does ZNE work, and why linear extrapolation?
12. How did you pick the qubit layout?
13. How much QPU time did you use, and where is the evidence? (evidence/job_log.csv)
14. Is your method general (would it work for another lattice size or temperature)? Part 4 is the answer.

---

## Case study: the q28 readout fault (Part 2.14, 2026-11-12)

Short version: one qubit's readout went bad in the middle of our first Part 2.14 run. A simple built-in
check in the data caught it. ZNE cannot repair that kind of error, so we reran on a clean layout and kept the
faulty run as evidence. (Answers Q12 "how did you pick the layout?" and part of Q11.)

### Timeline
| Time (local) | What happened |
|---|---|
| 09:16 | Calibration: notebook default (2,2) layout has q58 readout error 47.6%. We plan a shifted layout instead; its q28 (System 4) reads 1.25%. |
| 12:53 | New calibration: q58 recovered (1.1%). q28 coherence is weak (T1 44 us, T2 51 us) but readout is fine. Layouts now roughly equal; we keep the shift for consistency. |
| 13:57 | Recheck before submitting: no faults, q28 readout still ~1.25%. 64 jobs submitted as one Batch. |
| 14:19-14:31 | Part 2.14 batch runs. |
| 14:26 | New calibration: **q28 readout 24.7%**. Spotted at the recheck before Part 3; Part 3 held. |
| 14:41 | 2.14 graded 8.14/10. Per-job diagnostic shows q28 was already bad when the batch started (14:20). |
| ~14:50 | 2.14 rerun + Part 3 submitted together on the (now clean) notebook default layout, same seeds. |

### How the reset-0 diagnostic caught it
- At N_resets = 0 the circuit only prepares a random bitstring and measures it. Each (initial state, twirl)
  setting is a definite 0 or 1 on every site, so a perfect device gives |<Z_i>| = 1 for every site.
- With readout error p, a measured bit is flipped with probability p, so |<Z_i>| = 1 - 2p. That makes
  reset 0 a free, per-qubit readout check inside the real experiment, under the real conditions of the run.
- What we saw (16 reset-0 jobs, 14:20-14:24):
  - 11 System sites: |<Z>| = 0.984-0.988 (p about 0.7%).
  - Site 4 (q28): |<Z>| = 0.41-0.89, mean 0.66, so p ranged from about 6% to 30% (mean about 17%).
    It changed from job to job, which is typical of a fluctuating defect (TLS) near the qubit.
- The calibration snapshot at 13:57 could not have warned us: calibrations are hourly snapshots, and the fault
  appeared between them. The in-data check is what found when it started.
- Evidence: evidence/part2_14_energies_2026-11-12.json (field q28_check), evidence/job_log.csv.

### Why ZNE cannot fix a readout error
- ZNE makes the gate noise stronger on purpose: each two-qubit gate is folded (G -> G G^dag G with probability p),
  giving noise factors lambda = 1, 1.5, 2. Then we fit a line and read off the value at lambda = 0.
- The measurement is not folded. A readout error p multiplies every expectation value involving site 4
  by the same factor (1 - 2p) at every lambda. The whole line is scaled, and so is its intercept.
  Extrapolating to zero gate noise leaves you with "zero gate noise, same broken readout".
- Measurement twirling (random X before readout, undone in software) only makes the error symmetric
  (0->1 as likely as 1->0). That is why the damage is a clean shrink towards 0, but it does not undo it.
- The xslow post-selection does not catch it either: it flags errors during idle windows in the circuit, not a
  wrong label at the final readout. Shots kept were normal (68-84%).
- Effect on the energy: site 4 enters its own Z and X field terms and 4 of the 17 bonds ((1,4), (3,4), (4,5),
  (4,7)). Shrinking those terms towards 0 makes the system look hotter than it is (energy pulled up towards 0).

### Why we reran instead of correcting
1. The error is systematic: it is a bias in the mean, not extra spread, so the error bars do not show it.
2. A correction (divide site-4 terms by 1 - 2p) needs p for every job, but p fluctuated between 6% and 30%
   during the run. Any correction would be our guess, and we could not defend it to the panel.
3. A rerun was cheap: 64 jobs, ~256 s of QPU, well inside the budget (total stays under ~13 min, far
   below the 30 min priority threshold).
4. Part 3 needed a clean layout anyway. Submitting the rerun and Part 3 in one Batch on the same layout keeps
   Parts 2 and 3 consistent: same qubits, same calibration window.
5. Same seeds as the first run, so the logical circuits are identical: the only difference between the two
   runs is the hardware. That makes the original run a controlled "before" picture.
6. Nothing is thrown away: the first run stays in job_info/qdc26_small_gibbs_job_ids_ibm_boston.yaml and
   submitted_results/part2_results.pkl. The notebook's "best results" cells (174-175) are made for exactly this case:
   they let the better run count.

### What we changed in our procedure
- Recheck calibration immediately before every submission, not just once per part.
- After every batch, run the reset-0 readout check per qubit before trusting the energies.
- Prefer the layout that is clean *now* over consistency with an earlier choice when a qubit is clearly broken.

### Likely panel questions
- "Why not just use readout mitigation (TREX/M3)?" It would help, but it is outside the notebook's pipeline, and
  with p drifting from job to job, a calibration taken once would be stale anyway. Avoiding the qubit is cleaner.
- "Couldn't the low |<Z4>| be real physics?" No: at reset 0 nothing has happened to the state yet; every other site
  reads 0.986. Only a measurement fault explains one site at 0.66.
- "How do you know the rerun is better and not just luckier?" Same seeds and same circuits: compare reset-0
  |<Z>| per site (should be ~0.98 everywhere) and the energies point by point.
