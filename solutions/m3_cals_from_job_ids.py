# QDC 2026 Track B: rebuild the M3 readout calibrations from their saved job IDs (not graded).
# Survives a session restart: the original submit script built the calibration in an in-memory thread.
# Uses mthree's own post-processing (_job_thread, 'balanced' method), fed with the finished jobs wrapped by
# runningman (which adds get_counts() to Sampler results), so the numbers are exactly what M3 would have produced.
#
# Usage (from the repo root):   python solutions/m3_cals_from_job_ids.py
#   -> writes evidence/m3_cals/m3_cals_<layout>_fromjobs.json for every calibration job that is DONE,
#      and prints the status of the others. Safe to rerun; it never submits anything.
import json
import sys
from pathlib import Path

import numpy as np
import mthree
from mthree.generators import HadamardGenerator
from mthree.mitigation import _job_thread

# job IDs from evidence/job_log.csv (M3 cal rows, Batch a47ac60e-ca18-4a8c-8681-825c1e50e21c)
CAL_JOBS = {
    "layout22_default": dict(
        job_ids=["dbr2ubejjaos73ai7rq0"],
        qubits=[38,39,48,50,52,54,57,58,66,68,70,72] + [29,33,49,51,53,55,47,71,65,67,69,73]),
    "layout33_flipy": dict(
        job_ids=["dbr2ubgk09pc73au6h2g"],
        qubits=[102,104,106,108,110,112,96,97,98,84,86,88,90,92,94,77,78,79,62,64,66,68,70,72,56,57,58,
                44,46,48,50,52,54,37,38,39,101,105,107,109,111,113,103,87,91,83,85,89,93,95,65,73,61,63,
                67,69,71,43,45,47,49,51,53,55,25,29,33]),
}
OUT_DIR = Path(__file__).resolve().parents[1] / "evidence" / "m3_cals"


def build_cals(jobs, qubits, num_system_qubits=156, backend_name="ibm_boston"):
    """M3 calibration from finished balanced-calibration jobs (objects with .result().get_counts(), .metrics())."""
    generator = HadamardGenerator(len(qubits))
    counts = []
    for job in jobs:
        c = job.result().get_counts()
        counts.extend(c if isinstance(c, list) else [c])
    if len(counts) != generator.length:
        raise ValueError(f"expected {generator.length} calibration circuits, got {len(counts)}")
    shots_per_circuit = sum(counts[0].values())
    mit = mthree.M3Mitigation()
    mit.single_qubit_cals = [None] * num_system_qubits
    mit.cal_method = "balanced"
    mit.cal_shots = shots_per_circuit * generator.length // 2      # same bookkeeping as M3 (2 x cal_shots in total)
    mit._balanced_shots = shots_per_circuit * generator.length
    mit.cals_file = None
    mit.system_info = {"name": backend_name}
    _job_thread(jobs, mit, qubits, len(qubits), generator)        # mthree's own balanced-cal builder
    if mit._job_error:
        raise mit._job_error
    return mit


def main():
    from qiskit_ibm_runtime import QiskitRuntimeService
    from runningman.job import RunningManJob
    service = QiskitRuntimeService()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_done = True
    for name, cfg in CAL_JOBS.items():
        jobs = [service.job(j) for j in cfg["job_ids"]]
        status = [j.status() for j in jobs]
        if any(s != "DONE" for s in status):
            all_done = False
            print(f"{name}: not ready {dict(zip(cfg['job_ids'], status))}")
            continue
        mit = build_cals([RunningManJob(j) for j in jobs], cfg["qubits"])
        out = OUT_DIR / f"m3_cals_{name}_fromjobs.json"
        mit.cals_to_file(str(out))
        p = {q: round(float(1 - (mit.single_qubit_cals[q][0, 0] + mit.single_qubit_cals[q][1, 1]) / 2), 4) for q in cfg["qubits"]}
        worst = sorted(p.items(), key=lambda kv: -kv[1])[:4]
        print(f"{name}: saved {out.name} (timestamp {mit.cal_timestamp}); worst mean flip prob {worst}; "
              f"M3-flagged faulty: {mit.faulty_qubits}")
    return 0 if all_done else 1


if __name__ == "__main__":
    sys.exit(main())
