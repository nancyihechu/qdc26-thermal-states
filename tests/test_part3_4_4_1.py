"""Local checks for Part 3.4 (ZNE) and Part 4.1 (the (3,3) kagome lattice). No QPU, no network.

The physical-layout checks use evidence/ibm_boston_coupling_map.json (saved read-only from backend.coupling_map).
Run:  python tests/test_part3_4_4_1.py   (prints ALL PASSED)
"""
import importlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebook"))     # utils/
sys.path.insert(0, str(ROOT / "solutions"))

LZ = importlib.import_module("part3_4_linear_zne")
PZ = importlib.import_module("part3_4_perform_zne")
PZ.linear_zne = LZ.linear_zne                   # in the notebook both live in one namespace
HL = importlib.import_module("part4_1_hardware_layouts")
KE = importlib.import_module("part4_1_kagome_edge_set")
SE = importlib.import_module("part4_1_SE_Coupling")
import utils.gibbs_circuit_gen_utilities as gcu

results = []


def check(name, ok):
    results.append(bool(ok))
    print(f"{name}: {bool(ok)}")


# ---------------------------------------------------------------- 3.4 linear_zne
lam = np.array([1.0, 1.5, 2.0])
check("3.4 exact line E = -0.8 + 0.1*lambda -> intercept -0.8", np.isclose(LZ.linear_zne(lam, -0.8 + 0.1 * lam), -0.8))
y = np.array([-0.70, -0.62, -0.57])
xm, ym = lam.mean(), y.mean()
b = ((lam - xm) * (y - ym)).sum() / ((lam - xm) ** 2).sum()      # least-squares slope, by hand
check("3.4 noisy points: intercept = textbook least-squares formula", np.isclose(LZ.linear_zne(lam, y), ym - b * xm))

# ---------------------------------------------------------------- 3.4 perform_zne
rng = np.random.default_rng(5)
intercepts = rng.normal(-0.9, 0.05, size=8)                       # 8 randomizations
slopes = rng.normal(0.15, 0.02, size=8)
p = [0.0, 0.25, 0.5]
lam = 1 + 2 * np.array(p)
per_rand = intercepts[:, None] + slopes[:, None] * lam[None, :]   # rows: randomizations, columns: noise factors
energies = {(0.25, 7): (per_rand, per_rand.mean(0), per_rand.std(0, ddof=1) / np.sqrt(8))}
out = PZ.perform_zne(energies, p, 0.25, 7)
check("3.4 perform_zne mean = mean of per-randomization intercepts", np.isclose(out["zne"], intercepts.mean()))
check("3.4 perform_zne error = SEM of intercepts", np.isclose(out["zne_err"], intercepts.std(ddof=1) / np.sqrt(8)))
check("3.4 returns plain floats", isinstance(out["zne"], float) and isinstance(out["zne_err"], float))


# ---------------------------------------------------------------- 4.1 bonds vs what evolve_ZZ really applies
class _PhaseTracker:
    """CNOT + rz/rzz circuits only add phases to parities of the input bits: track those parities."""
    def __init__(self, n):
        self.p = [1 << q for q in range(n)]
        self.terms = defaultdict(float)
        self.two_qubit = []

    def cx(self, c, t):
        self.p[t] ^= self.p[c]
        self.two_qubit.append((c, t))

    def rzz(self, th, a, b):
        self.terms[self.p[a] ^ self.p[b]] += th
        self.two_qubit.append((a, b))

    def rz(self, th, a):
        self.terms[self.p[a]] += th


def evolve_zz_terms(Lx, Ly, n):
    orig = gcu.cnot
    gcu.cnot = lambda qc, c, t: qc.cx(c, t)   # cnot() is H.CZ.H == CX
    try:
        tr = _PhaseTracker(n)
        gcu.evolve_ZZ(tr, 0.25, Lx, Ly)
    finally:
        gcu.cnot = orig
    undone = all(tr.p[q] == 1 << q for q in range(n))
    terms = {tuple(q for q in range(n) if m >> q & 1): th for m, th in tr.terms.items() if abs(th) > 1e-12}
    return terms, tr.two_qubit, undone


for (Lx, Ly, NS, n) in [(2, 2, 12, 24), (3, 3, 36, 67)]:
    edges = KE.kagome_edge_set(Lx, Ly)
    terms, _, undone = evolve_zz_terms(Lx, Ly, n)
    zz = {k for k in terms if len(k) == 2 and max(k) < NS}
    check(f"4.1 ({Lx},{Ly}) evolve_ZZ CNOTs undo themselves, only System ZZ terms, angle 2*dt",
          undone and set(terms) == zz and all(np.isclose(v, 0.5) for v in terms.values()))
    check(f"4.1 ({Lx},{Ly}) kagome_edge_set == bonds evolve_ZZ applies ({len(edges)} bonds)",
          len(edges) == len(set(edges)) and {tuple(sorted(e)) for e in edges} == zz)

e33 = KE.kagome_edge_set(3, 3)
check("4.1 59 bonds, i<j, all System indices", len(e33) == 59 and all(i < j < 36 for i, j in e33))
deg = np.bincount(np.array(e33).ravel(), minlength=36)
check("4.1 every site has 2-4 bonds (kagome bulk = 4)", deg.min() >= 2 and deg.max() == 4)

# ---------------------------------------------------------------- 4.1 SE_Coupling
ALLOWED = {7: {7, 11}, 11: {12, 16}, 14: {15, 20}, 18: {21, 25}, 20: {23, 26}}   # env index n -> options
state = np.random.get_state()
s22 = SE.SE_Coupling(2, 2)
check("4.1 (2,2) unchanged (0..11) and draws no random numbers",
      list(s22) == list(range(12)) and np.random.get_state()[1].tolist() == state[1].tolist())
samples = []
for seed in range(400):
    np.random.seed(seed)
    samples.append(SE.SE_Coupling(3, 3))
check("4.1 (3,3) length 31 = N_E", all(len(s) == 31 for s in samples))
check("4.1 every pick is one of the figure's options",
      all(s[n] in ALLOWED[n] for s in samples for n in ALLOWED) and
      all(len({s[n] for s in samples}) == 1 for n in range(31) if n not in ALLOWED))
check("4.1 both options of each two-way bath qubit occur", all({s[n] for s in samples} == ALLOWED[n] for n in ALLOWED))
check("4.1 no System qubit coupled twice in one sample", all(len(set(s)) == 31 for s in samples))
check("4.1 all 36 System qubits reachable", set().union(*map(set, samples)) == set(range(36)))
np.random.seed(123); a = SE.SE_Coupling(3, 3)
np.random.seed(123); b = SE.SE_Coupling(3, 3)
check("4.1 reproducible under a fixed global seed", a == b)

# ---------------------------------------------------------------- 4.1/4.2 physical layout on ibm_boston
cmap_file = ROOT / "evidence" / "ibm_boston_coupling_map.json"
if cmap_file.exists():
    coupled = {tuple(sorted(e)) for e in json.load(open(cmap_file))["edges"]}
    for (Lx, Ly, NS, n) in [(2, 2, 12, 24), (3, 3, 36, 67)]:
        lay = HL.hardware_layouts(Lx, Ly)
        _, gates, _ = evolve_zz_terms(Lx, Ly, n)
        check(f"4.2 ({Lx},{Ly}) layout: {n} distinct physical qubits", len(lay) == n == len(set(lay)))
        check(f"4.2 ({Lx},{Ly}) every evolve_ZZ two-qubit gate sits on an ibm_boston coupler",
              all(tuple(sorted((lay[a], lay[b]))) in coupled for a, b in gates))
        if (Lx, Ly) == (3, 3):
            pairs = {(s, 36 + k) for smp in samples for k, s in enumerate(smp)}
        else:
            pairs = {(s, 12 + k) for k, s in enumerate(SE.SE_Coupling(2, 2))}
        check(f"4.2 ({Lx},{Ly}) every System-Environment pair sits on an ibm_boston coupler",
              all(tuple(sorted((lay[s], lay[e]))) in coupled for s, e in pairs))
else:
    print("(skipping physical-layout checks: evidence/ibm_boston_coupling_map.json not found)")

print("\nALL PASSED" if all(results) else f"\nFAILED {results.count(False)} check(s)")
sys.exit(0 if all(results) else 1)
