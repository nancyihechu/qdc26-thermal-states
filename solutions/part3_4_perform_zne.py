# QDC 2026 Track B: thermal-states, Part 3.4 (graded with linear_zne, 10 pts total). Paste into the perform_zne cell.
import numpy as np


def perform_zne(energies,  # energy data as returned from energy_from_results
                NOISE_AMP, # noise amplification probabilities
                BETA,      # inverse temperature
                RESETS,    # n_{resets}
                ):
    """Linear ZNE, fit once per independent randomization."""

    noise_factors = 1 + 2*np.array(NOISE_AMP)

    energy_per_randomizations, _, _ = energies[(BETA, RESETS)]

    # rows = randomizations, columns = noise factors: one straight-line fit (and intercept) per row
    zne_estimates = np.array([linear_zne(noise_factors, row) for row in energy_per_randomizations])
    zne_mean = zne_estimates.mean()
    zne_sem = zne_estimates.std(ddof=1) / np.sqrt(len(zne_estimates))

    return {
        "zne": float(zne_mean),
        "zne_err": float(zne_sem),
    }
