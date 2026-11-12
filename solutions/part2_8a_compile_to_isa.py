# QDC 2026 Track B: thermal-states, Part 2.8A (graded, 1.5 pts). Paste into the compile_to_isa cell.
from qiskit.transpiler import PassManager, generate_preset_pass_manager
from utils.gibbs_transpilation_utilities import RemoveGlobalPhasePass


def compile_to_isa(logical_circuits, backend, layout):
    """Backend-aware transpilation (same settings as the original generator)."""
    pm = generate_preset_pass_manager(
        backend=backend,
        initial_layout=layout,   # virtual qubit k -> physical qubit layout[k] (System first, then bath)
        optimization_level=0,    # no re-synthesis: keep the hand-built Trotter layers and their depth
    )
    isa_circuits = pm.run(logical_circuits)   # translate to the backend's gates (rx, rz, rzz, cz, ...)
    return PassManager([RemoveGlobalPhasePass()]).run(isa_circuits)
