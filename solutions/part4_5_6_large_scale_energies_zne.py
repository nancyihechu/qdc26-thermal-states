# QDC 2026 Track B: thermal-states, Part 4.5 (cell 163) and 4.6 (cell 165): the same chain as Part 3, at (3,3).
# --- 4.5: raw and post-selected energies, large-scale geometry and the large ZNE grid -------------------------
part4_energies_raw = energy_from_results(
    part4_results, Lx_L, Ly_L, NS_L, edge_indices_L, nbits_L,
    LARGE_BETA, LARGE_QPU_RESET, NOISE_AMP=LARGE_NOISE_AMP, post_select=False)
part4_energies_ps = energy_from_results(
    part4_results, Lx_L, Ly_L, NS_L, edge_indices_L, nbits_L,
    LARGE_BETA, LARGE_QPU_RESET, NOISE_AMP=LARGE_NOISE_AMP, post_select=True)   # prints surviving-shot fractions

# --- 4.6: one linear ZNE fit per randomization, then mean +- SEM ---------------------------------------------
part4_zne_raw = perform_zne(part4_energies_raw, LARGE_NOISE_AMP, LARGE_BETA, LARGE_QPU_RESET)
part4_zne_ps = perform_zne(part4_energies_ps, LARGE_NOISE_AMP, LARGE_BETA, LARGE_QPU_RESET)
