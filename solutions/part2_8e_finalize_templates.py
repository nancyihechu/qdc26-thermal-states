# QDC 2026 Track B: thermal-states, Part 2.8E (graded, 1.5 pts). Paste into the finalize_templates cell
# (only the two TODO entries of scheduling_pm change; the rest is the notebook's code).
import numpy as np
from qiskit.circuit.library import XGate
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDynamicalDecoupling
from utils.post_selection_with_resets import AddPostSelectionMeasuresWithResets
from utils.restore_reset_barriers import RestoreResetBarriers


def finalize_templates(templates, backend, layout, post_selection=True,
                       *, return_pre_dd=False):
    """Post-selection and scheduled DD, with the original order and settings."""
    if post_selection and "xslow" not in backend.target:
        raise ValueError("'xslow' is not in backend.target -- load the backend with a "
                         "calibration_id that provides it")

    if post_selection:
        ps_pm = PassManager([AddPostSelectionMeasuresWithResets("xslow")])
        templates = [ps_pm.run(template) for template in templates]

    # Snapshot after post-selection but before barrier restoration/scheduling/DD.
    pre_dd = [c.copy() for c in templates] if return_pre_dd else None
    scheduling_pm = PassManager([
        RestoreResetBarriers(barrier_qubits=layout),  # provided: restores the reset-window barriers removed by boxing
        ALAPScheduleAnalysis(backend.instruction_durations),   # start every gate as late as possible -> exact idle windows
        PadDynamicalDecoupling(
            durations=backend.instruction_durations,
            dd_sequence=[XGate(), XGate()],                    # X then X = identity; refocuses slow phase drift while idle
            skip_reset_qubits=True,
        ),
    ])
    scheduled = scheduling_pm.run(templates)
    return (scheduled, pre_dd) if return_pre_dd else scheduled
