# Decisions log

Record every choice and why. The panel will ask.

| Date/time | Part | Decision | Why | Who |
|---|---|---|---|---|
| | 2.4 | Backend: | (team-assigned Heron r3) | |
| | 2.5 | Qubit layout: | (checked against calibration: worst CZ edges were ...) | |
| | 2.9 | Shots / randomizations: | | |
| | 3.x | ZNE noise factors: | | |

- 2026-11-12 | Part 2.4 | BACKEND_NAME = "ibm_boston" | Heron r3, 156 qubits, confirmed via backend.processor_type = {'family': 'Heron', 'revision': '3'}. The only other backend on the instance, ibm_phoenix, is Nighthawk r2 and does not match what the notebook requires.
- 2026-11-12 | Part 1.2 | alpha=1.75, t_tot=0.75, nTrot=3, nSteps=50, nSamples=100, omega_max=max(4gx,4gz,4)=8 | Values prescribed by the notebook (cells 8, 18). Statevector only. Scored 10/10. Team name Quantum_Tigers (join_team).
- 2026-11-12 | Part 2.5 | Qubit layout: kept the notebook default [38,39,48,50,52,54,57,58,66,68,70,72] + [29,33,49,51,53,55,47,71,65,67,69,73] for Part 2.8 (circuit build only, no job) | ibm_boston calibration at build time, worst CZ edges among these qubits: (33,39) 0.00318, (48,49) 0.00304, (69,70) 0.00301. PROVISIONAL: re-check calibration before the Part 2.14 QPU run.
- 2026-11-12 | Part 2.8 | twirling local_pauli/active, optimization_level=0, DD = [X, X], CONNECT_TO_QPU=True, RUN_QPU_SMALL=False | Prescribed by the notebook; local_pauli is the only group that twirls fractional rzz (BuildError otherwise, verified locally). Two-qubit depth 385. No job submitted.
- 2026-11-12 | Part 3.4 | linear_zne = np.polyfit intercept; perform_zne fits once per randomization | Notebook prescribes a linear fit and mean +- SEM of intercepts. Scored 10/10. ZNE_NOISE_AMP (cell 123) NOT chosen yet: decide before the Part 3 QPU run.
- 2026-11-12 | Part 2.7/4.x | rzz angle range confirmed [0, pi/2] on ibm_boston (target.supported_angle_bound, read-only) | Our angle 0.505 is valid; negative signs are built with X gates (evolve_HSE).
- 2026-11-12 | Part 4.1/4.2 | (3,3) layout = figure mapping (figures/large-scale_hardware-layout.png): System [2,4,...,79], Env [1,5,...,93] | Chosen by Nancy for grading. Every evolve_ZZ gate and System-bath pair is a real ibm_boston coupler (tests). PROVISIONAL for the Part 4.7 QPU run: re-check calibration and translate the lattice if needed. Two-qubit depth 385 (same as (2,2)). Scored 4.1 10/10, 4.2 5/5.
- 2026-11-12 | Part 2.5/2.14/3 | (2,2) layout SHIFTED to [18,17,32,30,28,26,39,38,54,52,50,48] + [11,7,31,29,27,25,33,49,55,53,51,47] (cells 40 and 149, solutions/part4_1_hardware_layouts.py) | Approved by Nancy from notes/qpu_plan.md: on the 09:16 calibration the default had q58 (System 7) readout error 47.6%. Pre-flight passed (depth 385, no SWAP, all 2q gates on couplers, rzz angles in [0, pi/2], 58.6 us, tests pass; evidence/preflight_layout22_2026-11-12.json). CAVEAT: calibration refreshed at 12:53; q58 recovered (1.1%) and q28 (System 4 in the new layout) dropped to T1 44 us / T2 51 us. On 12:53 data the two layouts are roughly equal; revisit before Part 2.14.
- 2026-11-12 | Part 3/4 | ZNE_NOISE_AMP = LARGE_NOISE_AMP = [0.0, 0.25, 0.5] (lambda 1, 1.5, 2) | Approved by Nancy; reasoning in notes/qpu_plan.md section 4 (cheapest, stays in the linear regime, notebook's suggested grid).
- 2026-11-12 | Execution | Pilot job dbr1lrvv5hds73dgu04g (beta=100, N_resets=7, random_0, seed 842, 6,400 executions) submitted in Batch mode | Approved by Nancy (est. 4.0 s). Confirms Batch is allowed on our instance. Real runs to use Batch to cut queue waits.
- 2026-11-12 | Pilot result | dbr1lrvv5hds73dgu04g DONE, usage 4 s vs 4.0 s estimate (ratio 0.87-1.13 given 1 s rounding); queued 5m10s, running->finished 2m48s | Plan's QPU table stands (~7.5 min total).
- 2026-11-12 | Parts 2-3 | Keep the shifted (2,2) layout for ALL of Parts 2 and 3 | Nancy: consistency across the whole sweep matters more than the small 12:53 calibration differences.
- 2026-11-12 | Part 2.14 | Do NOT reuse the pilot as random_0 | Nancy: a 4 s saving is not worth one point from a different calibration window. Pilot kept as a usage/timing calibration only.
- 2026-11-12 | Execution | Submit Part 2.14 (64 jobs) as one Batch via submit_to_QPU_batch (solutions/part2_9_submit_batch.py) | Nancy: queue wait is the real constraint. Original submit_to_QPU kept unchanged.
- 2026-11-12 | Part 2.14 | Submitted 64 jobs (409,600 executions, est. ~242 s QPU) as Batch 06ed6fa2-87c8-4f6b-883a-4d8423b003c5 at 14:15-14:17, calibration 13:57 rechecked first (no faulty qubits, no 2q error >= 2%, readout mean 0.72%). IDs in notebook/job_info/qdc26_small_gibbs_job_ids_ibm_boston.yaml and evidence/job_log.csv. RUN_QPU_SMALL set back to False. | Approved by Nancy.
- 2026-11-12 | Pilot sanity (local) | Pilot beta=100, r7: E/NS raw -0.753, post-selected -0.837 (68% kept), noiseless ref -0.990 | Pipeline end to end OK; gap is what ZNE (Part 3) is for.
- 2026-11-12 | Part 2.14 | Batch 06ed6fa2 done: 64/64 DONE, 256 s QPU (est 242; every job billed 4 s, whole-second rounding), first job running 14:18:58, last finished 14:30:34 (11.6 min wall) | Running QPU total 260 s incl. pilot.
- 2026-11-12 | Part 2.14 | Graded 8.14/10 with the raw energies (cell 111 as written). Post-selection keeps 68-84% of shots and moves deep points ~0.05-0.07 closer to the reference. | evidence/part2_14_grade.txt, evidence/part2_14_energies_2026-11-12.json.
- 2026-11-12 | Part 2.14 data quality | q28 (System 4) readout was bad DURING the whole batch, not only after the 14:26 calibration: in reset-0 jobs |<Z4>| was 0.49-0.89 vs 0.98 on the other sites (implied readout error ~6-25%, fluctuating). Calibration at 14:26 reports 24.7%. Affects site 4's field terms and 4 of 17 bonds. | Found by per-job check; a clean rerun could raise the 2.14 score (part2_best cells 174-175).
- 2026-11-12 | Part 3 | NOT submitted: held for Nancy's decision because q28 readout is 24.7% on the 14:26 calibration. Old default layout is clean on that calibration (System readout max 2.1%, no T2 < 60 us, max 2q error 0.32%). | Nancy had asked for the shifted layout for consistency; a dead readout changes that trade-off, so it is her call.
