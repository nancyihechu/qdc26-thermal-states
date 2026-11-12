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

What each one does, in one picture: attach a small "fridge" (bath qubits) to the magnet,
let them swap energy for a short time, throw the fridge's heat away (reset), repeat.
- alpha = 1.75: how hard the fridge is pressed against the magnet. Stronger = faster cooling,
  but the method is only exact for weak coupling, so the final state is slightly off (fixed-point error).
- t_tot = T = 0.75: contact time per cycle. Short = shallow circuit. Cost: a bath qubit tuned to
  energy omega also accepts transitions off by about 1/T, so energy matching is blurry.
- nTrot = 3: the contact time is cut into 3 slices to turn it into gates, dt = T/3 = 0.25.
  Each slice is the symmetric split X/2, ZZ+Z, X/2.
- nSteps = 50: number of cool-then-reset cycles (N_resets). Output has 51 rows: row 0 = start.
  With N_E = 1 a single bath qubit reaches one of 12 spins per cycle, so 50 cycles is only
  about 50 x 1/12 = 4 "visits per spin". That is why the second plot rescales x by N_E/N_S.
- nSamples = 100: independent random repeats (random start, random omegas, random +-X/Y/Z couplings).
  The algorithm is random; only the average means something. Error bar = std / sqrt(100).
- omega_max = max(4 g_x, 4 g_z, 4) = 8: bath gaps are drawn uniformly from (0, 8]. A bath qubit
  can only absorb a magnet transition whose energy is close to its gap, so the range must reach the
  big local energy steps, but going far beyond wastes samples on gaps that match nothing.
- seed is fixed per (beta, N_E) so results are reproducible. Results are divided by N_S = 12
  to give energy per spin (E/N_S), which is what is graded.
- Panel one-liner: alpha, T and N_Trot are deliberately aggressive to keep the hardware circuit
  shallow; the price is that even a noiseless run lands near, not exactly on, the Gibbs state.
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

Verified: tests/test_trotter.py compares evolve_HSE (all six +-X/Y/Z cases) and evolve_HX against
the exact matrix exponential. evolve_HZ, SE_Coupling, init_system and one_Trot_step are checked by
the grader only (2.6: 5/5, 2.7: 11.5/11.5).

### Why evolve_HSE needs basis changes
- The hardware has one two-qubit rotation, rzz. It only "speaks Z": it adds a phase that depends on
  whether the two qubits agree or disagree along the Z axis. So rzz can only make Z (x) Z couplings.
- We need O_S (x) X_E, with O = X, Y or Z on the magnet and always X on the bath.
- Trick: turn the qubit so the axis we need lines up with Z, use rzz, turn it back.
  Like a tool that only works vertically: rotate the object, use the tool, rotate the object back.
- Why that works: sandwiching a rotation as V^dagger . e^{-i theta P} . V gives e^{-i theta V^dagger P V}.
  So "turn, rzz, turn back" is exactly an rzz about the turned axis.
- The turns:
  - Bath, always X: H before and after. H swaps the X and Z axes (H Z H = X).
  - Magnet X: H before and after, same reason.
  - Magnet Y: sdg then h before, h then s after. sdg turns the Y axis onto X, H turns X onto Z
    (check: S H Z H S^dagger = S X S^dagger = Y). Undo in reverse order.
  - Magnet Z: nothing, rzz already speaks Z.
- Angle: theta = 2 * alpha * f * dt/2 = alpha * f * dt = 1.75 * 1.155 * 0.25 = 0.505 rad,
  using f = 1/sqrt(T) = 1.155 (the flat envelope normalised over T).

### Why X gates on the bath qubit flip the sign
- An X gate is a bit flip: it swaps |0> and |1>. Z gives +1 for |0> and -1 for |1>.
  Flip, measure Z, flip back, and you read the opposite answer: X Z X = -Z.
- So X_E . rzz(theta) . X_E is an rzz where the bath's Z has turned into -Z, i.e. the coupling
  O_S (x) X_E becomes -O_S (x) X_E. That is the "-" jump operator.
- Putting the minus sign on the bath instead of the magnet gives the same result, because the minus
  sign belongs to the whole product. Doing it on the bath keeps one recipe for X, Y and Z alike.
- Mathematically X_E rzz(theta) X_E = rzz(-theta). The notebook uses X gates rather than a negative
  angle; as far as I know IBM's fractional rzz only accepts angles between 0 and pi/2,
  so keeping theta = +0.505 is hardware-safe. (Check backend.target before the panel.)
