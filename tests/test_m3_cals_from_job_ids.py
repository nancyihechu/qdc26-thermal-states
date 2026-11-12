"""Offline check of solutions/m3_cals_from_job_ids.build_cals: synthetic balanced-calibration counts from a known
readout model must give back the known flip probabilities. No QPU, no network."""
import sys, tempfile, datetime
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solutions"))
from m3_cals_from_job_ids import build_cals
from mthree.generators import HadamardGenerator
import mthree

rng = np.random.default_rng(1)
qubits = [38, 39, 48, 50, 52, 7, 9]
p01 = {q: rng.uniform(0.002, 0.05) for q in qubits}          # P(read 0 | prepared 1)
p10 = {q: rng.uniform(0.002, 0.03) for q in qubits}          # P(read 1 | prepared 0)
gen = HadamardGenerator(len(qubits)); shots = 2 * 10000 // gen.length + 1
counts = []
for target in gen:                                           # same convention as mthree: target[::-1][k] -> qubits[k]
    t = list(target)[::-1]
    c = {}
    for _ in range(shots):
        bits = []
        for k, q in enumerate(qubits):
            flip = rng.random() < (p01[q] if t[k] == 1 else p10[q])
            bits.append(t[k] ^ int(flip))
        key = "".join(map(str, bits))[::-1]                  # rightmost char = first qubit
        c[key] = c.get(key, 0) + 1
    counts.append(c)

class FakeJob:
    def result(self):
        class R: pass
        r = R(); r.get_counts = lambda: counts; return r
    def metrics(self):
        return {"timestamps": {"running": datetime.datetime.now(datetime.timezone.utc).isoformat()}}

mit = build_cals([FakeJob()], qubits)
ok = all(abs(mit.single_qubit_cals[q][1, 0] - p10[q]) < 0.01 and abs(mit.single_qubit_cals[q][0, 1] - p01[q]) < 0.015 for q in qubits)
print("recovered P(1|0), P(0|1) within shot noise:", ok)
with tempfile.TemporaryDirectory() as d:
    f = str(Path(d) / "c.json"); mit.cals_to_file(f)
    m2 = mthree.M3Mitigation(); m2.cals_from_file(f)
    rt = all(np.allclose(m2.single_qubit_cals[q], mit.single_qubit_cals[q]) for q in qubits)
print("cals file round trip:", rt)
print("\nALL PASSED" if ok and rt else "\nFAILED"); sys.exit(0 if ok and rt else 1)
