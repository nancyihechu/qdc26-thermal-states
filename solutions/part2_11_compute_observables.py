# QDC 2026 Track B: thermal-states, Part 2.11 (graded with get_vals, 5 pts total).
# Paste into the compute_observables cell. gx and gz are the notebook globals (gx = 0.5, gz = 2.0, Part 2.2 cell).
import numpy as np


def compute_observables(Zi,   # list of <Z_i> for each System qubit i
                        ZZij, # list of <Z_i Z_j> for each System coupling edge <i,j> on the kagome lattice
                        Xi,   # list of <X_i> for each System qubit i
                        NS,   # number of system qubits
                        ):

    M_Z = np.mean(Zi)   # average <Z_i> over the System qubits
    M_X = np.mean(Xi)   # average <X_i> over the System qubits
    E_over_N = (np.sum(ZZij) + gx * np.sum(Xi) + gz * np.sum(Zi)) / NS   # H_AFIM term by term, per spin
    return M_Z, M_X, E_over_N
