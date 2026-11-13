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
- Mathematically X_E rzz(theta) X_E = rzz(-theta). Why not just use a negative angle?
  CONFIRMED on ibm_boston (read-only, 2026-11-12): the fractional rzz is calibrated only for
  0 <= theta <= pi/2. backend.target.supported_angle_bound('rzz', [angle]) is True for 0, 0.505 and pi/2,
  False for -0.505, -1e-6 and pi/2 + 0.01; qiskit-ibm-runtime rejects jobs outside [0, pi/2].
  Our theta = +0.505 is inside the range. For a *fixed* negative angle the IBM transpiler would fold it
  itself: compile_to_isa(rzz(-0.505)) came back as X, rzz(+0.505), X - exactly our trick. It cannot do
  this for an unbound parameter, so building the sign in by hand keeps every rzz valid by construction.

## 2.8 From circuit to hardware (compile, twirl, finalize)
Pipeline: logical circuit -> compile_to_isa -> box_and_build -> finalize_templates -> QuantumProgram.
- compile_to_isa: translate into ibm_boston's own gates (rx, rz, rzz, cz, x, measure, reset) and
  place virtual qubit k on physical qubit layout[k]. optimization_level=0: do not "improve" the circuit,
  because we built the Trotter layers by hand to be shallow, and a re-synthesis could change the depth.
- Two-qubit depth of the 7-reset demo circuit: 385 layers of cz/rzz (grader: "ideal depth", 1/1).

### Samplomatic twirling, in plain terms
- Problem: real gates have small *systematic* errors (e.g. always over-rotating by the same tiny angle).
  Systematic errors add up in the same direction every layer, like a slightly bent ruler used many
  times. That is hard to predict and hard to mitigate.
- Fix (Pauli twirling): before a gate layer, apply a random Pauli (I, X, Y or Z) to each active qubit,
  and after it apply the "undo" Pauli, chosen so that the *ideal* circuit is unchanged. Every run uses
  a different random choice, so the systematic error points a different way each time. Averaged over
  runs it becomes plain random (Pauli) noise, which behaves predictably. Part 3's ZNE relies on that.
- No extra gates: the random Paulis are merged into the single-qubit rz-rx-rz rotations that are already
  there. Only the *angles* change from twirl to twirl.
- Samplomatic splits this into two objects:
  - template: the circuit with blank angle slots (2988 of them in our 24-qubit circuit). The hardware
    compiles it once.
  - samplex: the recipe that fills those slots with a fresh random twirl, plus our own inputs
    (init[0..11] for the start bitstring, post_rot for the readout basis: 13 inputs), and records which
    readout bits the twirl flipped.
  Boxing (generate_boxing_pass_manager) is the step that marks which layers/measurements get twirled.
- twirling_group = "local_pauli": rzz(0.505) is not a Clifford gate, so an arbitrary Pauli pushed through
  it would not come out as a Pauli. The other groups refuse it (BuildError: "Non-Clifford and unbound
  fractional entanglers are only supported for ... LOCAL_PAULI"; checked in tests/test_part2_8_11.py).
- twirling_strategy = "active": only qubits that do something in a layer are twirled.
- Measurement twirling: a random X just before readout flips the recorded bit. The samplex returns the
  flip f, and the true bit is b XOR f. This turns readout bias (e.g. a 1 misread as 0 more often than
  the reverse) into symmetric noise.
- Our check: 20 random twirls of a test circuit, flips undone, give the same outcome probabilities as
  the untwirled circuit to 7e-8 (float32 rounding).

### finalize_templates (post-selection checks + dynamical decoupling)
- xslow checks add an extra register meas_ps used for post-selection in Part 3 (not used in Part 2).
- Barriers around each bath reset are restored, then ALAPScheduleAnalysis gives every gate an exact start
  time (as late as possible), so the idle gaps are known.
- PadDynamicalDecoupling fills idle gaps with X ... X. Two X's multiply to the identity, so the ideal
  circuit is unchanged, but slow phase drift picked up in the first half is reversed in the second half
  (like a spin echo). It skips qubits still in their fresh |0> state (skip_reset_qubits=True).
- Twirling acts on gates and readout; DD acts on idle time. Different problems, both used.
- Demo circuit: 2650 X pulses and 4903 delays added; DD leaves the unitary unchanged (exact-matrix test).

## 2.11 From measured bits to energy, in plain terms
H_S = sum_<ij> Z_i Z_j + g_x sum_i X_i + g_z sum_i Z_i, so E/N_S needs <Z_i>, <Z_i Z_j> and <X_i>.
- A qubit can be read out in only one basis per shot, so every setting is run twice:
  - Z basis (basis index 0, post_rot = 0): read the bits as they are.
  - X basis (basis index 1, post_rot = pi/2): the circuit ends with rz(pi/2) then rx(pi/2) on every System
    qubit. That pair turns the X axis onto the Z axis, so a normal Z readout now reports X
    (checked numerically: the measured observable is exactly +X).
- Bit -> number: bit 0 means +1, bit 1 means -1.
  - <Z_i> = average over shots of (+-1) on qubit i.
  - <Z_i Z_j> = average of the product: +1 when the two bits agree, -1 when they differ.
    Same Z-basis shots, no extra run needed.
  - <X_i> = the same "Z" recipe applied to the X-basis shots.
- Before averaging, every bit is XOR-ed with its twirl flip (measurement_flips.meas). Without that, the
  random readout X's would scramble the signs (tested: results change if flips are ignored).
- get_vals returns one value per (initial bitstring, twirl). Bits are little-endian: qubit 0 is the
  rightmost character of the Pauli label, e.g. zstring([0, 2], 4) = "IZIZ".
- compute_observables: M_Z = mean <Z_i>, M_X = mean <X_i>,
  E/N_S = (sum of the 17 bond values + 0.5 * sum <X_i> + 2.0 * sum <Z_i>) / 12.
  Sanity check: all spins up (Z = +1, X = 0) gives (17 + 24)/12 = 3.42. Every term is at its maximum
  (all bonds "unhappy", all spins against the field), so no Z bitstring can have higher energy.

## 3.4 Zero-noise extrapolation (ZNE), in plain terms
- We cannot switch the noise off, but we can turn it *up* on purpose. Each two-qubit gate is "folded"
  with probability p (replaced by gate, gate-inverse, gate: same ideal action, three times the noise),
  so the noise level becomes lambda = 1 + 2p. lambda = 1 is the circuit as it is.
  In this repo (utils/gibbs_transpilation_utilities.py, CZReplacementPass): CZ -> CZ CZ CZ (CZ is its own
  inverse), and rzz(t) -> rzz(t), X rzz(t) X, rzz(t). The middle block is rzz(-t), the inverse, built with
  the same X trick as in 2.7 because negative rzz angles are not allowed on the hardware.
- Measure the energy at three or more lambdas (e.g. p = 0, 0.25, 0.5 -> lambda = 1, 1.5, 2), fit a
  straight line E(lambda) = a + b*lambda, and read off the line at lambda = 0: the intercept a.
  Like measuring how a ruler's reading drifts as you heat it, then extrapolating back to "no heat".
- linear_zne: np.polyfit(lambda, E, 1) returns (slope, intercept); we return the intercept.
- perform_zne: one fit per randomization (each row of energy_per_randomization), then the mean of
  those intercepts is the estimate and their standard error (std / sqrt(N)) is the error bar.
  Fitting each randomization separately keeps every fit on the *same* random circuit at all lambdas,
  which is what makes the comparison fair.
- Limits: a straight line is an assumption (curvature gives a bias); extrapolating also magnifies the
  scatter, so ZNE error bars are larger than raw ones. ZNE removes hardware noise only, not the
  algorithm's own fixed-point error (the gap to the exact Gibbs state stays).
- Twirling matters here: ZNE works best when the noise is random (Pauli-like), which twirling ensures.

## 4.1 The (3,3) kagome lattice, in plain terms
- 36 System spins + 31 bath qubits = 67 qubits. Same pattern as (2,2), just three "rows of triangles".
- Layout of the System sites (virtual numbers, figures/large-scale_virtual-layout.png):
  four horizontal chains of six sites (0-5, 9-14, 18-23, 27-32), joined by "apex" sites
  (6,7,8 / 15,16,17 / 24,25,26 / 33,34,35) that each close a triangle with the two sites above
  and connect down to the next chain.
- Bonds (kagome_edge_set): 4 chains x 5 bonds = 20, plus 39 diagonal bonds to and from the apexes = 59.
  Bulk sites have 4 neighbours (two triangles share each corner); edge sites have 2 or 3.
- How we know it is right: read off the figure (green lines; a green line passing through a bath qubit
  is still a System bond), AND independently extracted from the provided evolve_ZZ: that circuit is only
  CNOTs and Z-rotations, so tracking which input bits each qubit carries tells exactly which Z_i Z_j phases
  it applies. Both give the same 59 bonds (tests/test_part3_4_4_1.py). The same method reproduces the known
  (2,2) list exactly.
- Bath pairing (SE_Coupling): now N_E = 31 < N_S = 36, so not every spin gets its own bath qubit.
  26 bath qubits have one partner. Five sit between two spins and pick one at random each cycle
  (np.random.choice): 43 -> 7 or 11, 47 -> 12 or 16, 50 -> 15 or 20, 54 -> 21 or 25, 56 -> 23 or 26.
  So each cycle couples 31 of the 36 spins, and over many cycles every spin gets cooled.
- Hardware: the same picture is placed on ibm_boston (figures/large-scale_hardware-layout.png).
  Checked against the real coupling map: every evolve_ZZ gate and every System-bath pair lands on a
  physical coupler, so no SWAPs are needed and the two-qubit depth should not grow with size.
- Result (4.2): the 67-qubit, 7-reset circuit has two-qubit depth 385, exactly the same as the 24-qubit one.
  Every triangle and bath coupling runs in parallel, so a bigger lattice means more gates per layer, not
  more layers. The grader's comment: "observe that the depth is independent of the system size".

## Part 2.14: the first real QPU energies

- What we measured: E/N_S after 0, 1, 3 and 7 bath resets, for a hot bath (beta = 0.25) and a cold bath (beta = 100).
  Each point averages 8 random circuit realizations x 5 random starting bitstrings x 10 twirls x 64 shots.
- Reset 0 should be about 0 (random starting states). Each reset pumps energy out into the bath, so the energy
  drops; the cold bath pulls it lower (-0.70 raw at 7 resets) than the hot one (-0.44).
- Why we land above the noiseless reference (-0.99 for the cold bath): hardware noise acts like an extra hot
  bath. Each gate error scrambles a little of the order we built up, and deeper circuits (more resets) collect more errors.
  At 7 resets the noise roughly cancels the gain from the extra cooling, so the curve flattens.
- Post-selection: the xslow checks flag shots where a qubit visibly misbehaved during the circuit; dropping them
  (keeping 68-84% of shots) brings the energy closer to the reference. ZNE (Part 3) attacks the remaining gate noise.
- Readout lesson: one qubit with bad readout (q28 here) shrinks every <Z> it touches towards 0, which looks exactly
  like heating. ZNE cannot fix that, because it amplifies gate noise, not measurement noise. That is why we check
  calibration right before every run.

## M3 readout correction (Parts 3 and 4.7)

- Every qubit misreads now and then: a 1 reported as 0 or the reverse, with probability p. Because we twirl
  the measurements, the error is symmetric, so it simply shrinks every <Z_i> by a factor (1 - 2p).
- M3 measures p for each qubit in a short calibration job (prepare known bitstrings, see what comes out) and
  undoes the shrink.
- Why we apply it to 1- and 2-bit "marginal" counts instead of whole bitstrings: M3 only works inside the set of
  bitstrings it actually saw. With 64 shots of a jumbled 12- or 36-bit state, almost every shot is a different
  string, so whole-string M3 has nothing to work with. For a single bit (2 outcomes) or a bond (4 outcomes), every
  outcome is seen and the correction is exact.
- Order: post-selection first (throw away flagged shots), then M3 (fix readout on the kept shots), then ZNE.
  ZNE cannot fix readout, because the measurement is not folded.

## What 4.7 showed (67 qubits)

- Post-selection kept only 17-28% of shots (vs ~80% at 24 qubits): with 3x more qubits and couplers, it is much
  more likely that at least one check fires in a shot. That is the price of scale for error detection.
- ZNE moved the energy from -0.69 to -0.83. The QMC reference is -1.4. That gap includes both hardware noise that
  folding does not amplify and the algorithm's own fixed-point error (which we could measure at 24 qubits but
  cannot here). The notebook warns that a large disagreement is expected at this size.
