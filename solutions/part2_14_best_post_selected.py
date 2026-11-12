# By default, "best" results / energies are saved as the same. 
# If you change your implementation and improve your results, please overwrite the "best" energy files. 
# Team (2026-11-12): the improved implementation (Bonus note above) = POST-SELECTED energies,
# energy_from_results(..., post_select=True) -- the Part 3 error-detection step -- of the better-quality 2.14 run.
# "Better" is decided by DATA QUALITY, never by closeness to the reference: the rerun on the default layout is used
# once it has landed and passes the reset-0 readout check; until then the first run (shifted layout, q28 fault) is used.
SHIFTED_LAYOUT_22 = [18,17,32,30,28,26,39,38,54,52,50,48] + [11,7,31,29,27,25,33,49,55,53,51,47]   # first 2.14 run
RERUN_JOB_FILE = Path(f"./job_info/qdc26_small_gibbs_job_ids_{BACKEND_NAME}_rerun_default_layout.yaml")


def energies_ps_on_layout(results, layout22):
    """Post-selected E/NS. The PostSelector is rebuilt on the layout the jobs actually ran on."""
    global hardware_layouts
    current = hardware_layouts
    hardware_layouts = lambda Lx_, Ly_: list(layout22) if (Lx_, Ly_) == (2, 2) else current(Lx_, Ly_)
    try:
        return energy_from_results(results, Lx, Ly, NS, edge_indices, nbits,
                                   SMALL_BETAS, SMALL_RESETS, post_select=True)
    finally:
        hardware_layouts = current


def reset0_readout_ok(results, threshold=0.90):
    """At N_resets = 0 every System site holds a definite bit, so |<Z_i>| = 1 - 2p (p = readout error).
    Fail if any site in any reset-0 job reads below the threshold (0.90 means p > 5%)."""
    worst = min(np.abs(get_vals(results[f"beta_{b}_resets_0"][rk][0], 0, [j], nbits)).mean()
                for b in SMALL_BETAS for rk in results[f"beta_{b}_resets_0"] for j in range(NS))
    print(f"  reset-0 readout check: worst per-job |<Z_i>| = {worst:.3f} (threshold {threshold})")
    return worst >= threshold


part2_rerun_results = retrieve_results(
    service, RERUN_JOB_FILE, CACHE_FILE=Path('./submitted_results/part2_rerun_results.pkl'))
print("first run (shifted layout):")
reset0_readout_ok(part2_results)
if part2_rerun_results:
    with open('submitted_results/part2_rerun_results.pkl', "wb") as f:
        pickle.dump(part2_rerun_results, f)
    print("rerun (default layout):")
if part2_rerun_results and reset0_readout_ok(part2_rerun_results):
    print("-> best = 2.14 RERUN (default layout), post-selected")
    part2_best_results = part2_rerun_results
    part2_best_energies = energies_ps_on_layout(part2_rerun_results, hardware_layouts(2, 2))
else:
    print("-> best = FIRST 2.14 run (shifted layout), post-selected")
    part2_best_results = part2_results
    part2_best_energies = energies_ps_on_layout(part2_results, SHIFTED_LAYOUT_22)

if part2_best_results:
    with open('submitted_results/part2_best_results.pkl', "wb") as f: 
        pickle.dump(part2_best_results, f)
    with open('submitted_results/part2_best_energies.pkl', "wb") as f: 
        pickle.dump(part2_best_energies, f)
else:
    print("Nothing saved -> retrieve the Part 2 results first (section 2.10).")
