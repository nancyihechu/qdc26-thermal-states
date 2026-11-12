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
