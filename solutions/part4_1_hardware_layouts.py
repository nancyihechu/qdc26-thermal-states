# QDC 2026 Track B: thermal-states, Part 4.1: (3,3) physical layout (not graded itself; Part 4.2 builds the 67-qubit circuit from it).
# Read off notebook/figures/large-scale_hardware-layout.png at the same positions as large-scale_virtual-layout.png.

def hardware_layouts(Lx, Ly):
    # convention: [system qubits, left to right, top to bottom] + [environment qubits in the order that they are paired with the ordered system qubits]
    layout_dict = {(2,2):[38,39,48,50,52,54,57,58,66,68,70,72] + [29,33,49,51,53,55,47,71,65,67,69,73],   # notebook default; back from the shifted layout 2026-11-12 (q28 readout fault, notes/panel_prep.md)
                   (3,3):[2,4,6,8,10,12, 16,17,18, 24,26,28,30,32,34, 37,38,39,       # System 0-17
                          42,44,46,48,50,52, 56,57,58, 64,66,68,70,72,74, 77,78,79]     # System 18-35
                       + [1,5,7,9,11,13, 3,27,31, 23,25,29,33,35,                       # Environment 36-49
                          45,53, 41,43,47,49,51, 63,65,67,69,71,73,75, 85,89,93],      # Environment 50-66
                   }
    return layout_dict[(Lx,Ly)]
