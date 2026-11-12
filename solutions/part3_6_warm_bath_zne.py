# QDC 2026 Track B: thermal-states, Part 3.6 (cell 142). Same analysis as Part 3.5, at beta = 0.25.
# Needs: perform_zne (3.4), part3_energies_raw/_ps (cell 127), statevector_reference, exact_thermal_density (cell 137).
BETA = 0.25
part3_zne_beta0p25_raw = perform_zne(part3_energies_raw, ZNE_NOISE_AMP, BETA, ZNE_RESET)   # one line fit per randomization
part3_zne_beta0p25_ps = perform_zne(part3_energies_ps, ZNE_NOISE_AMP, BETA, ZNE_RESET)     # same, on post-selected shots

_, energy_raw, energy_sem_raw = part3_energies_raw[(BETA, ZNE_RESET)]
_, energy_ps, energy_sem_ps = part3_energies_ps[(BETA, ZNE_RESET)]

lambdas = 1 + 2 * np.array(ZNE_NOISE_AMP)
ref = statevector_reference[BETA][ZNE_RESET].mean() / NS      # noiseless dissipative reference (same algorithm, no noise)
thermal_ref = exact_thermal_density(BETA)                      # exact Gibbs energy at beta = 0.25

fig, ax = plt.subplots(figsize=(5.2, 4.0), dpi=300)
ax.errorbar(lambdas, energy_raw, yerr=energy_sem_raw, fmt="o", capsize=3, label="raw QPU")
ax.errorbar(lambdas, energy_ps, yerr=energy_sem_ps, fmt="s", capsize=3, label="post-selected QPU")
ax.errorbar([0], [part3_zne_beta0p25_raw["zne"]], yerr=[part3_zne_beta0p25_raw["zne_err"]], fmt="D", mfc="none", capsize=3, label="raw ZNE estimate")
ax.errorbar([0], [part3_zne_beta0p25_ps["zne"]], yerr=[part3_zne_beta0p25_ps["zne_err"]], fmt="D", mfc="none", capsize=3, label="post-selected ZNE estimate")
ax.axhline(ref, ls="--", lw=1, color="k", label="noiseless dissipative reference")
ax.axhline(thermal_ref, ls="--", lw=1, color="r", label="exact reference")
ax.set_xlabel(r"nominal noise factor $\lambda$")
ax.set_ylabel(r"$E/N_S$")
ax.set_title(fr"$\beta={BETA},\ N_{{\rm resets}}={ZNE_RESET}$")
ax.grid(alpha=0.3)
ax.legend(fontsize=8)
fig.tight_layout()
print(f"beta=0.25: raw ZNE {part3_zne_beta0p25_raw['zne']:+.4f} +/- {part3_zne_beta0p25_raw['zne_err']:.4f} | "
      f"post-selected ZNE {part3_zne_beta0p25_ps['zne']:+.4f} +/- {part3_zne_beta0p25_ps['zne_err']:.4f} | "
      f"noiseless ref {ref:+.4f} | exact {thermal_ref:+.4f}")
