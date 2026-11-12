# Resume runbook (written 2026-11-12 16:45, for a fresh session on 2026-11-13)

State when this was written: everything committed; **all `RUN_QPU_*` flags are `False`; nothing needs submitting.**
Still queued on ibm_boston (227 jobs ahead at 16:30):

| What | Job IDs | Batch |
|---|---|---|
| Part 4.7, 8 jobs | `notebook/job_info/qdc26_large_gibbs_job_ids_ibm_boston_beta100.0.yaml` | 8d96ee7b-1a70-4173-99a6-2dab2e3dda51 |
| M3 cal, (2,2) default layout, 24 qubits | dbr2ubejjaos73ai7rq0 | a47ac60e-ca18-4a8c-8681-825c1e50e21c |
| M3 cal, (3,3) flip_y layout, 67 qubits | dbr2ubgk09pc73au6h2g | same |

The pipeline for 3.5, 3.6 and 4.7 is **pre-registered** (notes/decisions.md, 16:12): post-selection -> M3 -> linear ZNE.
Grade that pipeline once per part. Do **not** grade cell 171 (the 4.7 version without M3); it is evidence only.

**Rules that still apply:** no new QPU jobs without Nancy's yes; never resubmit, retrieve instead; never edit `upstream/`.

---

## 0. Reconnect (about 1 min)

```bash
cd /cluster/pixstor/dkhf3-lab/users/nancy/QDC26/thermal-states
conda activate qdc26
git status --short                    # expect clean
git log --oneline -3
grep -o '"RUN_QPU_[A-Z]* = [A-Za-z]*' notebook/thermal_states_challenge.ipynb   # all four must say False
```

## 1. What has landed? (read-only)

```bash
python tools/job_status.py            # status of every job without recorded usage
```
- `4.7: {'DONE': 8}` and `M3 cal: {'DONE': 2}` means go ahead.
- If any job is `ERROR` or `CANCELLED`, stop and tell Nancy. Do not resubmit without her yes.

## 2. Rebuild the M3 calibrations from their job IDs (read-only)

```bash
python tests/test_m3_cals_from_job_ids.py      # offline self-check, prints ALL PASSED
python solutions/m3_cals_from_job_ids.py       # writes evidence/m3_cals/m3_cals_<layout>_fromjobs.json for DONE jobs
```
- It prints the worst flip probabilities per layout. Sanity check: most qubits should be under 0.03.
  A flagged faulty qubit is worth a note in decisions.md, but don't drop data for it.
- Cells 176 and 180 load the newest `m3_cals_layout22_default_*.json` and `m3_cals_layout33_flipy_*.json`.
  The `_fromjobs` files sort last, so they are the ones used.

## 3. Part 3 regrade with M3 (needs the (2,2) cal only; about 3 min)

```bash
python tests/test_part3_4_4_1.py && python tests/test_part2_8_11.py && python tests/test_trotter.py   # all ALL PASSED
python tools/run_cells.py \
  --cells 3,16,19,34,36,38,40,44,46,51,53,55,57,59,64,68,72,80,96,98,100,103,105,111,123,125,127,129,131,135,137,142,176,177,178,179 \
  --allow-submit 98,123 --save 176,177,178,179 > /tmp/p3_m3.log 2>&1; echo EXIT $?
sed -n '/######## cell 176/,$p' /tmp/p3_m3.log | grep -v -i warning
```
- Cells 98 and 123 are allowed only because their `RUN_QPU` flags are `False`; they just define file names.
- Cells 176 and 178 print **before -> after** (post-sel ZNE -> post-sel + M3 ZNE) for beta=100 and beta=0.25.
- Cells 177 and 179 are the graders: copy their output verbatim into `evidence/part3_5_m3_grade.txt` and
  `evidence/part3_6_m3_grade.txt`.
- Score already recorded without M3: 3.5 = 4.71, 3.6 = 4.95. The server keeps the best per exercise.

## 4. Part 4.7 (needs the 4.7 jobs and the (3,3) cal; about 5-10 min)

```bash
python tools/run_cells.py \
  --cells 3,16,19,34,36,38,40,44,46,51,53,55,57,59,64,68,72,80,96,98,100,103,105,111,123,125,127,129,131,135,137,142,176,149,151,159,161,163,165,167,170,180,181 \
  --allow-submit 98,123,159 --save 161,163,165,167,170,180,181 > /tmp/p47.log 2>&1; echo EXIT $?
sed -n '/######## cell 161/,$p' /tmp/p47.log | grep -v -i warning
```
- Cell 176 runs again here only to define the M3 functions; it is not saved and nothing is graded twice.
- Cell 159 is allowed because `RUN_QPU_LARGE = False`; it only defines `LARGE_*` and prints "not submitting".
- Cell 163 prints the post-selection surviving fractions (expect lower than Part 3's ~80%).
- Cell 180 prints **before -> after**. Cell 181 is the grader: save its output verbatim to `evidence/part4_7_grade.txt`.
- **Do not run cell 171** (pre-registration).
- Reference shown in the notebook: QMC estimate -1.4 (cell 167). It is the exact thermal value, not a noiseless run
  of our circuit, so a large gap is expected.

## 5. Record

```bash
python tools/job_status.py --fill-usage      # usage_s for 4.7 and the M3 cals; prints the total QPU used
```
- **README.md tracker:**
  - 3.5-3.6 row: max(old 9.66, new 3.5 + new 3.6), since the server keeps best.
  - 4.7 row: the cell 181 score.
  - Total.
- **notes/decisions.md:** one line each for the M3 cals (timestamp, worst qubits), the Part 3 M3 regrade (before -> after,
  scores) and 4.7 (raw / post-sel / post-sel+M3 at each lambda, ZNE, survival, score, usage).
- **notes/concepts.md:** a short "M3 readout correction" paragraph (why marginal counts: the subspace argument), and
  "what 4.7 showed".

## 6. Commit

```bash
git add -A
git commit -m "Part 3 M3 regrade (3.5 x/5, 3.6 y/5) and Part 4.7 graded (z/15), post-sel + M3 + ZNE

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

## 7. Open items for Nancy

- **2.14 disclosure, deadline 2026-11-13 10:00** (decisions.md, PENDING ACTION): tell the organizers that the 8.73
  best-file submission used post-selected energies. Raw scores: 8.14 (first run), 8.49 (clean rerun).
- **Second submission?** 16 randomizations, lambda = 1, 1.25, 1.5, 2 costs ~176 s per part (3.5 or 4.7). It reduces the
  error bar (about 1/sqrt(2)), not the bias. Decide after seeing the 4.7 error bar against its gap to -1.4.
- **QPU so far:** 669 s before 4.7 and the M3 cals; expect about 763 s (12.7 min) once they are in.
- **Detached process:** `solutions/m3_calibration_submit.py` (pid 45869) may still be running and may also save
  `m3_cals_*_<date>.json` files. They hold the same data as the `_fromjobs` files, so either is fine.
