# QDC 2026 Track B: thermal-states, Part 2.8B (graded, 1.5 pts). Paste into the box_and_build cell.
from samplomatic import build
from samplomatic.transpiler import generate_boxing_pass_manager


def box_and_build(isa_circuits, *, return_boxed=False):
    """Create boxed circuits, template circuits and their matching samplexes."""
    boxing_pm = generate_boxing_pass_manager(
        enable_gates=True,
        enable_measures=True,
        twirling_group="local_pauli",   # the only group that can twirl fractional (non-Clifford) rzz gates
        twirling_strategy="active",     # twirl only qubits that act in a layer, not idle ones
        decomposition="rzrx",
        remove_barriers="after_stratification",
    )
    boxed_circuits = boxing_pm.run(isa_circuits)   # mark each gate layer and the measurements as twirl boxes

    templates = []
    samplexes = []
    for circ in boxed_circuits:
        template, samplex = build(circ)   # template: circuit with twirl slots; samplex: how to fill them
        templates.append(template)
        samplexes.append(samplex)

    if return_boxed:  # used only for the teaching demonstration
        return templates, samplexes, boxed_circuits
    return templates, samplexes
