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
