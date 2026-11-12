"""Status of every job in evidence/job_log.csv that has no usage yet; with --fill-usage, write usage_s for finished jobs.
Read-only on the QPU side: never submits anything.   Usage: python tools/job_status.py [--fill-usage]"""
import csv, sys, collections
from pathlib import Path
from qiskit_ibm_runtime import QiskitRuntimeService

LOG = Path(__file__).resolve().parents[1] / "evidence" / "job_log.csv"
svc = QiskitRuntimeService()
rows = list(csv.reader(open(LOG)))
by_part = collections.defaultdict(collections.Counter)
for r in rows[1:]:
    if r[6]:
        continue
    job = svc.job(r[5]); s = job.status(); by_part[r[1]][s] += 1
    if s == "DONE" and "--fill-usage" in sys.argv:
        u = job.metrics()["usage"]; r[6] = str(u.get("quantum_seconds", u.get("qpu_charge_time_seconds")))
    if s in ("ERROR", "CANCELLED"):
        print(f"  {r[1]} {r[5]}: {s} {job.error_message() or ''}")
for part, c in by_part.items():
    print(f"{part}: {dict(c)}")
if "--fill-usage" in sys.argv:
    csv.writer(open(LOG, "w", newline="")).writerows(rows)
    tot = sum(float(r[6]) for r in rows[1:] if r[6])
    print(f"usage filled; total QPU used so far: {tot:.0f} s ({tot/60:.1f} min)")
