# QDC 2026 Track B: thermal-states, Part 2.8C (graded, 1.5 pts). Paste into the samplex_parameter_values cell.
import numpy as np


def samplex_parameter_values(samplex, NS, ninit, ntwirls, seed,
                             post_rot_values=(0, np.pi / 2)):
    names = [p.name for p in samplex.parameters]
    idx = {name: i for i, name in enumerate(names)}
    rng = np.random.default_rng(seed)
    values = np.zeros((ninit, ntwirls, len(post_rot_values), len(names)))   # (init, twirl, basis, parameter)
    for ii in range(ninit):
        bits = rng.integers(0, 2, size=NS)   # beta=0: each bit 0 or 1 with prob 1/2 (same call as utils/statevector_thermal_prep.py)
        for tt in range(ntwirls):
            for basis, angle in enumerate(post_rot_values):
                for n in range(NS):
                    values[ii, tt, basis, idx[f"init[{n}]"]] = np.pi * bits[n]   # RX(0)|0>=|0>, RX(pi)|0>=|1>
                values[ii, tt, basis, idx["post_rot"]] = angle                     # 0 -> Z readout, pi/2 -> X readout
    return values
