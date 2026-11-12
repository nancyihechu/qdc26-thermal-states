# QDC 2026 Track B: thermal-states, Part 4.1 (graded with kagome_edge_set, 10 pts total). Paste into the Part 4.1 cell.
# Pairs read off the red ovals in notebook/figures/large-scale_virtual-layout.png.
import numpy as np

def SE_Coupling(Lx, Ly):
    # returns a list of system qubits -- one for each environment qubit -- to establish the system-environment couplings for a particular application of Phi (virtual indices, not the hardware layout).
    # Each entry is a small function, so random numbers are only drawn for the lattice actually requested
    # (a plain dict literal would also draw them on every (2,2) call and shift the global RNG stream).
    coupling_dict = {
        (2, 2): lambda: np.arange(12),

        (3, 3): lambda: [0, 1, 2, 3, 4, 5,                  # Env 36-41 (top-row ovals)
                         6,                                 # Env 42
                         int(np.random.choice([7, 11])),    # Env 43: two ovals (7 above, 11 to the right)
                         8, 9, 10,                          # Env 44, 45, 46
                         int(np.random.choice([12, 16])),   # Env 47: 12 to the right, 16 below
                         13, 14,                            # Env 48, 49
                         int(np.random.choice([15, 20])),   # Env 50: 15 above, 20 to the right
                         17, 18, 19,                        # Env 51, 52, 53
                         int(np.random.choice([21, 25])),   # Env 54: 21 to the right, 25 below
                         22,                                # Env 55
                         int(np.random.choice([23, 26])),   # Env 56: 23 to the right, 26 below
                         24,                                # Env 57
                         27, 28, 29, 30, 31, 32,            # Env 58-63 (bottom-row ovals)
                         33, 34, 35],                       # Env 64-66 (vertical ovals)
    }
    return coupling_dict[(Lx, Ly)]()
