# QDC 2026 Track B: thermal-states, Part 3.4 (graded with perform_zne, 10 pts total). Paste into the linear_zne cell.
import numpy as np


def linear_zne(noise_factors, # array of noise amplification factors (lambda)
               values,        # array of corresponding expectation values
               ):
    # perform a linear fit to the noise factors and return the zero-noise extrapolation estimate.
    slope, intercept = np.polyfit(noise_factors, values, 1)   # least-squares line  values = intercept + slope * lambda
    return intercept                                          # the line's value at lambda = 0 (zero noise)
