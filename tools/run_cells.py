# Copied from the session scratchpad on 2026-11-12 so a fresh session can use it (see notes/resume_runbook.md).
"""Run selected notebook cells one at a time in a fresh kernel (cwd = notebook/).

usage: python run_cells.py --cells 16,34,... [--save 40,42,...] [--extra file.py ...]
- Refuses any cell that sets RUN_QPU_* = True or is a known submit cell.
- Only the cells listed in --save get their new outputs written back to the notebook file.
- --extra files are executed after the cells, in the same kernel; their output is printed, never saved.
"""
import argparse, re, sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient

NB = Path("/cluster/pixstor/dkhf3-lab/users/nancy/QDC26/thermal-states/notebook/thermal_states_challenge.ipynb")
FORBIDDEN = {98, 123, 159}            # submit_to_QPU calls

ap = argparse.ArgumentParser()
ap.add_argument("--cells", required=True)
ap.add_argument("--save", default="")
ap.add_argument("--extra", nargs="*", default=[])
ap.add_argument("--allow-submit", default="")
ap.add_argument("--pre", nargs="*", default=[])
a = ap.parse_args()
cells = [x if x.startswith("f:") else int(x) for x in a.cells.split(",") if x]
save = {int(x) for x in a.save.split(",") if x}
allowed = {int(x) for x in a.allow_submit.split(",") if x}

nb = nbformat.read(NB, as_version=4)
for i in cells:
    if isinstance(i, str):
        continue
    src = nb.cells[i].source
    if i in allowed:
        continue
    if i in FORBIDDEN or re.search(r"RUN_QPU_\w+\s*=\s*True", src) or nb.cells[i].cell_type != "code":
        sys.exit(f"refusing cell {i}")

def show(cell):
    for o in cell.get("outputs", []):
        if o.output_type == "stream":
            print(o.text, end="")
        elif o.output_type in ("execute_result", "display_data"):
            print(o.get("data", {}).get("text/plain", "<display>"))
        elif o.output_type == "error":
            print("ERROR:", o.ename, o.evalue)

client = NotebookClient(nb, kernel_name="python3", timeout=3600,
                        resources={"metadata": {"path": str(NB.parent)}})
with client.setup_kernel():
    for f in a.pre:
        c = nbformat.v4.new_code_cell(Path(f).read_text()); nb.cells.append(c); client.execute_cell(c, len(nb.cells) - 1); show(c); nb.cells.pop()
    for i in cells:
        if isinstance(i, str):
            print(f"\n######## file {i[2:]}")
            c = nbformat.v4.new_code_cell(Path(i[2:]).read_text()); nb.cells.append(c)
            client.execute_cell(c, len(nb.cells) - 1); show(c); nb.cells.pop()
            continue
        print(f"\n######## cell {i}")
        client.execute_cell(nb.cells[i], i)
        show(nb.cells[i])
    for f in a.extra:
        print(f"\n######## extra {f}")
        c = nbformat.v4.new_code_cell(Path(f).read_text())
        nb.cells.append(c)
        client.execute_cell(c, len(nb.cells) - 1)
        show(c)
        nb.cells.pop()

if save:
    disk = nbformat.read(NB, as_version=4)
    for i in save:
        assert disk.cells[i].source == nb.cells[i].source
        disk.cells[i].outputs = nb.cells[i].outputs
        disk.cells[i].execution_count = nb.cells[i].execution_count
    nbformat.write(disk, NB)
    print("\nsaved outputs of cells", sorted(save))
