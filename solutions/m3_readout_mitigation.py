# QDC 2026 Track B: M3 readout mitigation as an extra post-processing step (NOT a graded function).
# get_vals, compute_observables, energy_from_results and perform_zne are unchanged; these are new functions
# that produce the same output format, so perform_zne and the graders can consume them directly.
#
# What it does, per job result and per (initial state, twirl, basis) setting:
#   1. logical bits = measured bits XOR measurement-twirl flips (the same bookkeeping exp_vals does),
#   2. drop the shots the post-selection mask rejects,
#   3. hand the System-bit counts to M3, which inverts the calibrated readout errors on those physical qubits,
#   4. compute <Z_i>, <Z_i Z_j> (Z-basis setting) and <X_i> (X-basis setting) from the corrected distribution.
# Then it averages over settings exactly like energy_density and calls compute_observables.
#
# Why this is valid with our twirled readout: the M3 calibration was taken with measurement twirling on, so it
# measures the same symmetrised flip probability p_i that our twirled data sees. For one qubit the correction is
# then exactly <Z_i> / (1 - 2 p_i); M3 also handles products like <Z_i Z_j> consistently.
import numpy as np
import mthree


def m3_from_symmetric_flips(p_by_qubit, num_qubits=156):
    """M3 object from per-qubit symmetric flip probabilities {physical qubit: p} (e.g. an in-situ estimate)."""
    mats = [None] * num_qubits
    for q, p in p_by_qubit.items():
        mats[q] = np.array([[1 - p, p], [p, 1 - p]], dtype=np.float32)   # columns: prepared 0 / 1
    mit = mthree.M3Mitigation()
    mit.cals_from_matrices(mats)
    return mit


def m3_system_expectations(res, mask, mit, layout, NS, edge_indices):
    """Readout-corrected <Z_i>, <Z_iZ_j> (Z basis) and <X_i> (X basis), one value per (init, twirl), like get_vals."""
    meas = np.asarray(res["meas"], dtype=bool)                          # (init, twirl, basis, shots, bits)
    flips = np.asarray(res["measurement_flips.meas"], dtype=bool)      # broadcastable to meas
    logical = np.logical_xor(meas, flips)[..., :NS]                    # System bits only (bit i <-> virtual qubit i)
    qubits = [int(q) for q in layout[:NS]]                             # bit i was measured on physical qubit layout[i]
    keep = np.ones(logical.shape[:4], dtype=bool) if mask is None else np.asarray(mask, dtype=bool)

    # M3 is applied to the MARGINAL counts of each observable (1 bit for Z_i, 2 bits for Z_iZ_j), not to the full
    # 12/36-bit strings. Reason: M3 corrects inside the subspace of OBSERVED bitstrings. With 64 shots of a
    # high-entropy state almost every shot is a different string, so the full-string correction has nowhere to move
    # probability and does (almost) nothing (verified on the first 2.14 run). On a 1- or 2-bit marginal all 2 or 4
    # outcomes are observed, the subspace is the full space and M3's inversion is exact.
    def marg_counts(shots, idxs):
        sub = shots[:, list(idxs)[::-1]].astype(np.uint8)                # M3 strings: rightmost char = first qubit
        keys, counts = np.unique(sub, axis=0, return_counts=True)
        return {"".join(map(str, k)): int(c) for k, c in zip(keys, counts)}

    def corrected(shots, idxs):
        quasi = mit.apply_correction(marg_counts(shots, idxs), [qubits[i] for i in idxs])
        return float(quasi.expval("Z" * len(idxs)))

    ninit, ntw = logical.shape[:2]
    Z = np.zeros((NS, ninit, ntw)); ZZ = np.zeros((len(edge_indices), ninit, ntw)); X = np.zeros((NS, ninit, ntw))
    for ii in range(ninit):
        for tt in range(ntw):
            for basis in (0, 1):
                shots = logical[ii, tt, basis][keep[ii, tt, basis]]
                if len(shots) == 0:
                    if basis == 0:
                        Z[:, ii, tt] = np.nan; ZZ[:, ii, tt] = np.nan
                    else:
                        X[:, ii, tt] = np.nan
                    continue
                single = [corrected(shots, [i]) for i in range(NS)]
                if basis == 0:
                    Z[:, ii, tt] = single
                    ZZ[:, ii, tt] = [corrected(shots, list(e)) for e in edge_indices]
                else:
                    X[:, ii, tt] = single
    return Z, ZZ, X


def m3_energy_density(res, mask, mit, layout, NS, edge_indices):
    """Same as energy_density (Part 2.13), with the M3 readout correction applied to the (post-selected) shots."""
    Z, ZZ, X = m3_system_expectations(res, mask, mit, layout, NS, edge_indices)
    _, _, E_over_N = compute_observables(np.nanmean(Z, axis=(1, 2)), np.nanmean(ZZ, axis=(1, 2)),
                                         np.nanmean(X, axis=(1, 2)), NS)
    return E_over_N


def m3_energy_from_results(results, mit, layout, Lx, Ly, NS, edge_indices, nbits, BETAS, RESETS,
                           NOISE_AMP=None, post_select=True):
    """Same output format as energy_from_results: {(beta, nreset): (per_random, mean, sem)}, readout-corrected.
    Post-selection masks are built exactly as in energy_from_results (PostSelector, 'edge' strategy)."""
    BETAS = BETAS if isinstance(BETAS, (list, tuple)) else [BETAS]
    RESETS = RESETS if isinstance(RESETS, (list, tuple)) else [RESETS]
    p_factors = [0.0] if NOISE_AMP is None else list(NOISE_AMP)
    out = {}
    for beta in BETAS:
        for nreset in RESETS:
            key_results = results[f"beta_{beta}_resets_{nreset}"]
            random_keys = sorted(key_results)
            if post_select:
                base_seed = BASE_SEED + 100 * nreset + int(beta)
                templates, _, _ = generate_gibbs_circuit(
                    backend, Lx, Ly, nreset, init_environment, H_tot_trot, hardware_layouts,
                    ALPHA=alpha, NTROT=nTrot, T_TOT=t_tot, GX=gx, GZ=gz,
                    beta=beta, noise=p_factors, seed=base_seed, init_system=init_system)
                post_selector = PostSelector.from_circuit(templates[0], backend.coupling_map)
            per = np.empty((len(random_keys), len(p_factors)))
            for kk in range(len(p_factors)):
                for rr, rk in enumerate(random_keys):
                    res = key_results[rk][kk]
                    mask = post_selector.compute_mask(res, strategy="edge") if post_select else None
                    per[rr, kk] = m3_energy_density(res, mask, mit, layout, NS, edge_indices)
            mean = per.mean(axis=0); sem = per.std(axis=0, ddof=1) / np.sqrt(len(random_keys))
            out[(beta, nreset)] = (per, mean, sem)
            for kk, p in enumerate(p_factors):
                print(f"[M3] beta={beta:6g} N_resets={nreset} lambda={1 + 2 * p}: E/NS = {mean[kk]:+.4f} +/- {sem[kk]:.4f}")
    return out
