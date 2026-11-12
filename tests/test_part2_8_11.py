"""Local checks for Part 2.8 (A-E, G) and 2.11. No QPU, no network.

Uses a small fake backend (GenericBackendV2 on a line, with rx/rzz) instead of ibm_boston.
Run:  python tests/test_part2_8_11.py   (prints ALL PASSED)
"""
import importlib
import sys
import warnings
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.quantum_info import Operator, Statevector
from qiskit.transpiler import CouplingMap

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebook"))     # utils/
sys.path.insert(0, str(ROOT / "solutions"))

A = importlib.import_module("part2_8a_compile_to_isa")
B = importlib.import_module("part2_8b_box_and_build")
C = importlib.import_module("part2_8c_samplex_parameter_values")
E = importlib.import_module("part2_8e_finalize_templates")
Q = importlib.import_module("part2_8_concepts")
GV = importlib.import_module("part2_11_get_vals")
CO = importlib.import_module("part2_11_compute_observables")
CO.gx, CO.gz = 0.5, 2.0          # notebook globals

results = []


def check(name, ok):
    results.append(bool(ok))
    print(f"{name}: {bool(ok)}")


BACKEND = GenericBackendV2(num_qubits=8, basis_gates=["cz", "rz", "sx", "x", "rx", "rzz", "id"],
                           coupling_map=CouplingMap.from_line(8), seed=1)
LAYOUT = [5, 6, 7]


def logical_circuit():
    qc = QuantumCircuit(3)
    qc.rx(0.3, 0)
    qc.h(1)
    qc.rzz(0.505, 0, 1)
    qc.rzz(0.505, 1, 2)
    qc.rx(0.7, 2)
    qc.measure_all()
    return qc


# ---------------------------------------------------------------- 2.8A compile_to_isa
logical = logical_circuit()
isa = A.compile_to_isa([logical], BACKEND, LAYOUT)[0]
# (RemoveGlobalPhasePass returns circuits without .layout, so read the mapping off the measurements:
#  measure_all puts virtual qubit k on classical bit k.)
measured_on = {isa.find_bit(i.clbits[0]).index: isa.find_bit(i.qubits[0]).index
               for i in isa.data if i.operation.name == "measure"}
check("2.8A layout: virtual k -> physical layout[k]", [measured_on[k] for k in range(3)] == LAYOUT)
check("2.8A no swaps, rzz count kept", isa.count_ops().get("rzz", 0) == 2 and "swap" not in isa.count_ops())
check("2.8A only backend gates", all(i.operation.name in BACKEND.target or i.operation.name in ("barrier", "measure")
                                     for i in isa.data))
# The provided RemoveGlobalPhasePass deletes explicit global_phase *instructions*; it does not
# zero circuit.global_phase (which no measurement can see anyway).
check("2.8A no global_phase instructions left", "global_phase" not in isa.count_ops())
lu = logical.remove_final_measurements(inplace=False)
iu = isa.remove_final_measurements(inplace=False)
lu_full = QuantumCircuit(8)
lu_full.compose(lu, qubits=LAYOUT, inplace=True)
check("2.8A same unitary as logical circuit (up to phase)", Operator(iu).equiv(Operator(lu_full)))

# ---------------------------------------------------------------- 2.8B box_and_build
templates, samplexes = B.box_and_build([isa])
template, samplex = templates[0], samplexes[0]
check("2.8B one template + samplex per circuit", len(templates) == 1 and len(samplexes) == 1)
out = samplex.sample(samplex.inputs().bind(), num_randomizations=20)
pv, flips = out["parameter_values"], out["measurement_flips.meas"]
check("2.8B sampled shapes", pv.shape == (20, template.num_parameters) and flips.shape == (20, 1, 3))


def readout_probs(circ):
    """Exact Born probabilities of the 3 measured qubits; outcome bit k belongs to physical qubit LAYOUT[k]."""
    return Statevector(circ.remove_final_measurements(inplace=False)).probabilities(LAYOUT)


# Exact check (statevector, no sampling): every twirled circuit, after XOR-ing its flip bits, gives the
# same outcome probabilities as the untwirled circuit. (Full matrices may differ by Z's acting on the
# |0> start state, which change nothing measurable, so we compare probabilities from |0...0>.)
p_ref = readout_probs(isa)
worst = 0.0
for r in range(20):
    p = readout_probs(template.assign_parameters(pv[r]))
    mask = sum(int(b) << k for k, b in enumerate(flips[r, 0]))      # flip bits as one integer
    p_logical = np.array([p[i ^ mask] for i in range(len(p))])       # logical outcome = measured XOR flips
    worst = max(worst, np.abs(p_logical - p_ref).max())
check(f"2.8B every twirl, flips undone = same outcome probabilities (max diff {worst:.1e})", worst < 1e-6)

try:
    from samplomatic import build
    from samplomatic.transpiler import generate_boxing_pass_manager
    pm = generate_boxing_pass_manager(enable_gates=True, enable_measures=True, twirling_group="pauli",
                                      twirling_strategy="active", decomposition="rzrx",
                                      remove_barriers="after_stratification")
    build(pm.run(isa))
    pauli_fails = False
except Exception as err:
    pauli_fails = type(err).__name__ == "BuildError"
check("2.8 q1: 'pauli' group cannot twirl fractional rzz (BuildError)", pauli_fails and Q.part2p8_answers["q1"] == "b")

# ---------------------------------------------------------------- 2.8C samplex_parameter_values
class _P:
    def __init__(self, name): self.name = name


class _S:   # deliberately scrambled column order
    parameters = [_P("post_rot"), _P("init[2]"), _P("init[0]"), _P("init[1]")]


v = C.samplex_parameter_values(_S(), 3, 4, 5, seed=7)
v2 = C.samplex_parameter_values(_S(), 3, 4, 5, seed=7)
v3 = C.samplex_parameter_values(_S(), 3, 4, 5, seed=8)
check("2.8C shape (init, twirl, basis, params)", v.shape == (4, 5, 2, 4))
check("2.8C init angles only 0 or pi", set(np.unique(v[..., 1:])) <= {0.0, np.pi})
check("2.8C same bitstring across twirls and bases", np.all(v[..., 1:] == v[:, :1, :1, 1:]))
check("2.8C post_rot = 0 (Z) / pi/2 (X)", np.all(v[:, :, 0, 0] == 0) and np.all(v[:, :, 1, 0] == np.pi / 2))
check("2.8C reproducible for a seed, differs for another", np.array_equal(v, v2) and not np.array_equal(v, v3))
rng = np.random.default_rng(7)
expected_bits = np.array([rng.integers(0, 2, size=3) for _ in range(4)])
col = {"init[0]": 2, "init[1]": 3, "init[2]": 1}
got_bits = np.stack([v[:, 0, 0, col[f"init[{n}]"]] / np.pi for n in range(3)], axis=1)
check("2.8C bits follow samplex.parameters order", np.array_equal(got_bits, expected_bits))

# ---------------------------------------------------------------- 2.8E finalize_templates (no post-selection: fake backend has no xslow)
idle = QuantumCircuit(3, 3)
idle.rx(0.4, 0)
idle.rx(0.9, 2)
idle.rzz(0.505, 1, 2)            # qubit 2 is pinned to act first (DD skips qubits still in their fresh |0> state) ...
idle.rzz(0.505, 0, 1)
idle.rzz(0.505, 0, 1)
idle.rzz(0.505, 0, 1)            # ... then idles for three two-qubit layers
idle.measure(range(3), range(3))
idle_isa = A.compile_to_isa([idle], BACKEND, LAYOUT)[0]
fin = E.finalize_templates([idle_isa], BACKEND, LAYOUT, post_selection=False)[0]
x_added = fin.count_ops().get("x", 0) - idle_isa.count_ops().get("x", 0)
check("2.8E DD pads idle time with an even number of X", x_added > 0 and x_added % 2 == 0)
strip = QuantumCircuit(fin.num_qubits)
for inst in fin.data:
    if inst.operation.name not in ("delay", "measure", "barrier"):
        strip.append(inst.operation, [fin.find_bit(q).index for q in inst.qubits])
check("2.8E DD leaves the unitary unchanged (exact matrices)",
      Operator(strip).equiv(Operator(idle_isa.remove_final_measurements(inplace=False))))

# ---------------------------------------------------------------- 2.11 zstring / get_vals
check("2.11 zstring little-endian", GV.zstring([0, 2], 4) == "IZIZ" and GV.zstring([3], 4) == "ZIII"
      and GV.zstring([], 3) == "III")

rng = np.random.default_rng(3)
I_, T_, S_, N_ = 2, 3, 400, 5
meas = rng.random((I_, T_, 2, S_, N_)) < 0.3
fl = rng.random((I_, T_, 2, 1, N_)) < 0.5
res = {"meas": meas, "measurement_flips.meas": fl}
logical_bits = meas ^ fl                                   # what was really measured
z = 1 - 2 * logical_bits.astype(int)                       # bit 0 -> +1, bit 1 -> -1
ok = True
for basis in (0, 1):
    for q in range(N_):
        ok &= np.allclose(GV.get_vals(res, basis, [q], N_), z[:, :, basis, :, q].mean(-1))
    ok &= np.allclose(GV.get_vals(res, basis, [1, 3], N_), (z[:, :, basis, :, 1] * z[:, :, basis, :, 3]).mean(-1))
check("2.11 get_vals = mean of (+-1) after undoing flips, per (init, twirl), Z and ZZ, both bases", ok)
no_flip = {"meas": meas, "measurement_flips.meas": np.zeros_like(fl)}
check("2.11 flips actually matter (sign changes where flipped)",
      not np.allclose(GV.get_vals(no_flip, 0, [0], N_), GV.get_vals(res, 0, [0], N_)))

# ---------------------------------------------------------------- 2.11 compute_observables
NS, NB = 12, 17
Mz, Mx, E1 = CO.compute_observables(np.ones(NS), np.ones(NB), np.zeros(NS), NS)
check("2.11 all spins up: E/N = (17 + 2*12)/12", np.isclose(E1, (17 + 2.0 * 12) / 12) and Mz == 1 and Mx == 0)
Zi, ZZ, Xi = rng.normal(size=NS), rng.normal(size=NB), rng.normal(size=NS)
E_loop = (sum(ZZ) + sum(0.5 * x for x in Xi) + sum(2.0 * z_ for z_ in Zi)) / NS
check("2.11 E/N matches term-by-term sum", np.isclose(CO.compute_observables(Zi, ZZ, Xi, NS)[2], E_loop))

print("\nALL PASSED" if all(results) else f"\nFAILED {results.count(False)} check(s)")
sys.exit(0 if all(results) else 1)
