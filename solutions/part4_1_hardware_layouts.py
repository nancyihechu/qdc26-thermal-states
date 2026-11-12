# QDC 2026 Track B: thermal-states, Part 4.1: (3,3) physical layout (not graded itself; Part 4.2 builds the 67-qubit circuit from it).
# Read off notebook/figures/large-scale_hardware-layout.png at the same positions as large-scale_virtual-layout.png.

def hardware_layouts(Lx, Ly):
    # convention: [system qubits, left to right, top to bottom] + [environment qubits in the order that they are paired with the ordered system qubits]
    layout_dict = {(2,2):[38,39,48,50,52,54,57,58,66,68,70,72] + [29,33,49,51,53,55,47,71,65,67,69,73],   # notebook default; back from the shifted layout 2026-11-12 (q28 readout fault, notes/panel_prep.md)
                   (3,3):[102,104,106,108,110,112,96,97,98,84,86,88,90,92,94,77,78,79,       # System 0-17
                          62,64,66,68,70,72,56,57,58,44,46,48,50,52,54,37,38,39]     # System 18-35
                       + [101,105,107,109,111,113,103,87,91,83,85,89,93,95,                       # Environment 36-49
                          65,73,61,63,67,69,71,43,45,47,49,51,53,55,25,29,33],      # Environment 50-66
                   # (3,3): figure layout mirrored top-bottom and shifted 10 rows (flip_y, dy=10) 2026-11-12:
                   # the only placement with no dead (error 1.0) gate in use on the 14:42 calibration (notes/decisions.md)
                   }
    return layout_dict[(Lx,Ly)]
