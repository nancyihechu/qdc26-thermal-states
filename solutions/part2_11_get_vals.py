# QDC 2026 Track B: thermal-states, Part 2.11 (graded with compute_observables, 5 pts total).
# Paste zstring and get_vals into the get_vals cell.
import numpy as np
from qiskit.quantum_info import SparsePauliOp
from qiskit_addon_utils import exp_vals


def zstring(idxs, nbits):
    # Return a Pauli label with 'Z' on the given qubit indices and 'I' elsewhere (little-endian).
    label = ["I"] * nbits
    for i in idxs:
        label[nbits - 1 - i] = "Z"   # qubit i is the i-th character from the right
    return "".join(label)


def get_vals(result,      # job result
             param_index, # selects the basis: 0 -> Z-basis shots, 1 -> X-basis shots
             idxs,        # indices of the Pauli Z operators for the particular expectation value
             nbits,       # total number of measurement bits (= NS + NE)
             mask=None,   # post-selection mask (used later)
             ):
    """<Z...Z> on the qubits in `idxs`, from one job result, one measurement basis.

    The `meas` register has axes (init, twirl, basis, shots, bits). We slice out the chosen
    basis and hand the (init, twirl, shots, bits) block to `exp_vals`, which applies the
    measurement-flip bookkeeping and (optionally) a post-selection mask, reduces the shots
    axis, and returns one expectation value per (init, twirl) sample.

    param_index selects the basis: 0 -> Z-basis shots, 1 -> X-basis shots.
    """

    bool_array = result["meas"][:, :, param_index, :, :]       # step 1: keep one basis -> (init, twirl, shots, bits)
    sp_op = SparsePauliOp(zstring(idxs, nbits))                 # step 2a: the Z...Z observable on those qubits
    basis_dict = exp_vals.get_measurement_bases(sp_op)[1]       # step 2b: {measured basis: [observable]} dictionary
    return np.array(exp_vals.executor_expectation_values(
        bool_array,
        basis_dict,
        measurement_flips=result["measurement_flips.meas"][:, :, param_index, :, :], # this takes care of twirling
        postselect_mask=None if mask is None else mask[:, :, param_index, :],
    ))[0][0]
