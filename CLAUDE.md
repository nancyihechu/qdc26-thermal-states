# QDC 2026, Track B: thermal-states challenge

Owner: Nancy Ihechu. Goal: 100/100 points, and Nancy must be able to explain every line to the review panel.

## Layout
- `notebook/` is a copy of `challenges/Track_B/thermal-states` from qiskit-community/qdc-challenges-2026. The notebook there is the authority. Run it from inside `notebook/` (it uses relative paths).
- `solutions/` holds the graded functions, one file per notebook section, with comments. Paste from here into the notebook.
- `tests/` holds local checks (no QPU). Run them before every grading call.
- `notes/` holds explanations and panel prep. Update `notes/decisions.md` whenever a choice is made (backend, layout, shots, ZNE settings).
- `evidence/` holds the job log and submitted result files. The panel can ask for them.
- `upstream/` is the untouched challenge repo, for reference. Never edit it.

## Rules for the assistant
- Read the cheat sheet `upstream/cheatsheet/README.md` first, and load only the documents it points to for the task.
- Use the versions in `upstream/requirements.txt`.
- Never run the whole notebook. Run cells one at a time, and run no job cell (any cell with `RUN_QPU_* = True`), Managed Workflow run or MCP job tool without Nancy's approval.
- Before any QPU job: estimate its cost, say it out loud, and wait for a yes. Budget: about 10 min QPU per notebook; above 30 min lowers the team's queue priority.
- Log every job ID in `evidence/job_log.csv` (date, part, beta, backend, job_id, usage_s, notes) right after submission. Retrieve finished jobs instead of resubmitting.
- Keep graded functions exactly as the checks expect; write variants as new functions.
- Never print or commit API keys. `.env` and credential files are git-ignored.
- Contest rule: no sharing or publishing solutions during the conference. This repo stays private.
- Teach as you go: when you write a graded function, add a short plain-language explanation to `notes/concepts.md` (what it does physically, and why that gate/angle). Keep explanations simple.

## GitHub
- GitHub CLI is at ~/bin/gh, logged in as nancyihechu. Repo: nancyihechu/qdc26-thermal-states (private).
- Commit after each graded exercise passes, with the score in the message.
