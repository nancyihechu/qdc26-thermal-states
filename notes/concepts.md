# Concepts, in plain terms (for the panel)

## The big picture
We want a quantum magnet at a chosen temperature (a Gibbs state, rho = e^{-beta H}/Z).
You cannot apply e^{-beta H} directly on a quantum computer because it is not unitary.
So we copy what nature does: put the magnet in contact with a small bath at the target temperature,
let them exchange energy briefly, throw the bath away (measure and reset it), repeat.
After enough rounds the magnet settles near the bath temperature.
MD analogy: this is a thermostat. The bath qubits play the role of the heat bath.

## The magnet (System)
H_S = sum_<ij> Z_i Z_j + g_x sum X_i + g_z sum Z_i on a kagome lattice, g_x = 0.5, g_z = 2.0.
- Z_i Z_j with + sign is antiferromagnetic: neighbours want opposite spins.
- Kagome is made of triangles. On a triangle three spins cannot all be opposite to each other,
  so some bond is always "unhappy". That is geometric frustration: many configurations tie for lowest energy.
- g_x X is a transverse field that makes it quantum (spins can flip); g_z Z is a longitudinal field.

## The bath (Environment)
H_E = -sum (omega_n / 2) Z_n. Each bath qubit is a two-level system with gap omega_n.
omega_n is drawn at random from (0, omega_max] every cycle, so the bath can absorb many different
energy gaps of the magnet without us knowing its spectrum. omega_max = max(4 g_x, 4 g_z, 4) = 8.

## Part 1 parameters
alpha = 1.75 (coupling strength), T = 0.75 (contact time per cycle), 3 Trotter steps,
50 cycles, 100 random repeats. beta = 0.25 is a hot bath, beta = 100 stands in for zero temperature.
- Colder bath -> lower final energy (where it settles).
- More bath qubits -> fewer cycles needed (how fast it settles).
- Shallow settings mean even a perfect simulation does not land exactly on the true Gibbs state
  ("fixed-point error"). This is a deliberate trade for hardware.

## 2.6 Initial states
- System starts at infinite temperature (beta = 0): every bitstring equally likely.
  We fake the mixed state by sampling random bitstrings. RX(theta) with theta = 0 gives |0>, theta = pi gives |1>.
  The angles are circuit parameters so one compiled circuit serves every random start.
- Bath qubit n is excited with the Boltzmann probability 1 / (1 + e^{beta omega_n}).
  Cold bath (beta = 100): essentially always |0>. Hot bath: closer to 50/50.
- Bitstring order is little-endian (q_{N-1} ... q_0), so bit n is at string position N-1-n.

## 2.7 Trotterisation
Split H into three groups whose terms commute inside each group:
H_Z (all Z and ZZ terms), H_X (transverse field), H_SE (magnet-bath coupling).
Second-order (symmetric) Trotter step: SE(dt/2) X(dt/2) Z(dt) X(dt/2) SE(dt/2).
Symmetric ordering cancels the leading error term, so it is more accurate per step.

Angle rule: Qiskit rotations carry a factor 1/2, R_P(theta) = e^{-i theta P/2}.
To get e^{-i c P t} use theta = 2 c t.
- H_X: rx(2 g_x dt/2) on each System qubit.
- H_Z: rz(2 g_z dt) on System qubits; rz(-omega_n dt) on bath qubits (coefficient -omega_n/2); ZZ bonds via provided evolve_ZZ.
- H_SE: coupling O_S x X_E with O in {+-X, +-Y, +-Z}, picked at random (jump operators).
  Hardware only has rzz (Z x Z), so rotate bases first:
  H turns Z into X; sdg then h turns Z into Y; then rzz; then undo.
  Negative sign: X on the bath qubit before and after rzz flips the sign (X Z X = -Z).
  Angle: 2 * alpha * f * dt/2.

Verified: tests/test_trotter.py compares every piece against the exact matrix exponential.
