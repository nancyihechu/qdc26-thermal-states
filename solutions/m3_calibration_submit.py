# QDC 2026 Track B: M3 readout calibration jobs (not graded). Approved by Nancy 2026-11-12 (< 1 min QPU).
# One Batch, two calibrations: (2,2) default layout (24 qubits; Part 3 + 2.14 rerun) and (3,3) flip_y (67 qubits; 4.7).
# Measurement twirling is ON, as in our experiments (otherwise the M3 correction is biased: cheat sheet).
# Balanced method: 2^(floor(log2 n)+1) circuits sharing 2 x 10,000 shots -> ~20,000 executions ~ 7 s per layout.
import csv, datetime, sys
import mthree
from qiskit_ibm_runtime import QiskitRuntimeService, Batch

LAYOUTS = {
    "layout22_default": [38,39,48,50,52,54,57,58,66,68,70,72] + [29,33,49,51,53,55,47,71,65,67,69,73],
    "layout33_flipy": [102,104,106,108,110,112,96,97,98,84,86,88,90,92,94,77,78,79,62,64,66,68,70,72,56,57,58,
                       44,46,48,50,52,54,37,38,39,101,105,107,109,111,113,103,87,91,83,85,89,93,95,65,73,61,63,
                       67,69,71,43,45,47,49,51,53,55,25,29,33],
}
backend = QiskitRuntimeService().backend("ibm_boston")
mits = {}
with Batch(backend=backend) as batch:
    print("M3 batch id:", batch.session_id, flush=True)
    for name, qubits in LAYOUTS.items():
        mit = mthree.M3Mitigation(backend)
        mit.system.set_suppression_options(twirling={"enable_measure": True})
        jobs = mit.cals_from_system(qubits, async_cal=True, runtime_mode=batch)
        for job in jobs:
            jid = job.job_id()
            with open("evidence/job_log.csv", "a", newline="") as f:
                csv.writer(f).writerow([datetime.datetime.now().isoformat(timespec="seconds"), "M3 cal", "", "",
                                        backend.name, jid, "", "~20000",
                                        f"batch={batch.session_id}; {name}; {len(qubits)} qubits; balanced; measure twirling on"])
            print(f"{name}: submitted {jid}", flush=True)
        mits[name] = mit
for name, mit in mits.items():                      # wait for each calibration and save it
    mit._thread.join()
    if mit._job_error:
        print(f"{name}: CALIBRATION FAILED: {mit._job_error}", flush=True)
        continue
    mit.cals_to_file(f"evidence/m3_cals/m3_cals_{name}_{datetime.datetime.now():%Y-%m-%d_%H%M}.json")
    print(f"{name}: calibration saved", flush=True)
print("DONE", flush=True)
