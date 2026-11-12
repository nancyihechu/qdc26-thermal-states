"""Checks each Trotter building block against the exact matrix exponential.

Run from the repo root:  python tests/test_trotter.py
No QPU, no account needed.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, SparsePauliOp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebook"))
sys.path.insert(0, str(ROOT / "solutions"))

import importlib
S = importlib.import_module("part1_and_2_6-2_7")
from utils.gibbs_circuit_gen_utilities import evolve_ZZ
S.evolve_ZZ = evolve_ZZ

dt, alpha, f = 0.25, 1.75, 1.3
ok = True

# evolve_HSE: one System qubit (0) and one Environment qubit (1).
# Qiskit Pauli labels read right to left, so "X" + op means X on qubit 1, op on qubit 0.
for op in "XYZ":
    for sgn in (1, -1):
        qc = QuantumCircuit(2)
        S.evolve_HSE(qc, 1, 1, dt, ["X", "Y", "Z"], ["XYZ".index(op)], [sgn], [0], f, alpha)
        U = expm(-1j * sgn * alpha * f * SparsePauliOp("X" + op).to_matrix() * dt / 2)
        good = np.allclose(Operator(qc).data, U)
        ok &= good
        print(f"evolve_HSE  {'+' if sgn > 0 else '-'}{op}: {good}")

qc = QuantumCircuit(2)
S.evolve_HX(qc, 2, dt, 0.5)
U = expm(-1j * 0.5 * (SparsePauliOp("IX") + SparsePauliOp("XI")).to_matrix() * dt / 2)
good = np.allclose(Operator(qc).data, U); ok &= good
print("evolve_HX:", good)

# Environment initialisation: beta=100 with omega>0 must leave the bath in |0...0>
np.random.seed(0)
qc = QuantumCircuit(5)
S.init_environment(qc, 2, [0.1, 50, 0.1], 100.0)
good = len(qc.data) == 0; ok &= good
print("cold bath stays |0>:", good)

# Bit ordering: negative omega at beta=1 -> almost surely excited
qc = QuantumCircuit(5)
S.init_environment(qc, 2, [-50, 50, -50], 1.0)
good = [qc.find_bit(i.qubits[0]).index for i in qc.data] == [2, 4]; ok &= good
print("bit ordering:", good)

print("\nALL PASSED" if ok else "\nSOMETHING FAILED")
