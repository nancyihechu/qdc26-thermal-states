# QDC 2026 Track B: thermal-states, Part 4.1 (graded with SE_Coupling, 10 pts total). Paste into the Part 4.1 cell.
# Bonds read off notebook/figures/large-scale_virtual-layout.png (green lines); cross-checked against the ZZ terms
# that utils.evolve_ZZ(3,3) applies (tests/test_part3_4_4_1.py).

def kagome_edge_set(Lx, Ly):
    # Returns the System-system ZZ bonds used in H_S and in the energy estimator.
    edge_set_dict = {
        (2, 2): [(0,2),(0,3),(1,4),(1,5),(2,3),(3,4),(4,5),(2,6),(3,7),
                 (4,7),(6,8),(6,9),(7,10),(7,11),(8,9),(9,10),(10,11)],

        (3, 3): [(0,1),(1,2),(2,3),(3,4),(4,5),                  # row 0-5 chain
                 (0,6),(1,6),(2,7),(3,7),(4,8),(5,8),            # row 0-5 -> apexes 6,7,8
                 (6,9),(7,10),(7,11),(8,12),(8,13),              # apexes 6,7,8 -> row 9-14
                 (9,10),(10,11),(11,12),(12,13),(13,14),         # row 9-14 chain
                 (9,15),(10,15),(11,16),(12,16),(13,17),(14,17), # row 9-14 -> apexes 15,16,17
                 (15,19),(15,20),(16,21),(16,22),(17,23),        # apexes 15,16,17 -> row 18-23
                 (18,19),(19,20),(20,21),(21,22),(22,23),        # row 18-23 chain
                 (18,24),(19,24),(20,25),(21,25),(22,26),(23,26),# row 18-23 -> apexes 24,25,26
                 (24,27),(25,28),(25,29),(26,30),(26,31),        # apexes 24,25,26 -> row 27-32
                 (27,28),(28,29),(29,30),(30,31),(31,32),        # row 27-32 chain
                 (27,33),(28,33),(29,34),(30,34),(31,35),(32,35)],# row 27-32 -> apexes 33,34,35  (59 bonds)
    }
    return edge_set_dict[(Lx, Ly)]
