# QDC 2026 Track B: thermal-states
# Paste each block into the matching notebook cell (replace the TODO lines).

import numpy as np
from qiskit.circuit import ParameterVector, QuantumCircuit

# ---------------------------------------------------------------- Part 1.2 (cell with run_thermal_prep)
gx, gz = 0.5, 2.0
alpha = 1.75
t_tot = 0.75
nTrot = 3
nSteps = 50
nSamples = 100
omega_max = max(4 * gx, 4 * gz, 4)   # = 8.0


# ---------------------------------------------------------------- Part 2.6 init_system
def init_system(circ, NS):
    init = ParameterVector("init", NS)
    for n in range(NS):
        circ.rx(init[n], n)
    return circ


# ---------------------------------------------------------------- Part 2.6 environment
def sample_boltzmann_zn(omega_n, beta):
    omega_n = np.asarray(omega_n, dtype=float)
    with np.errstate(over="ignore"):          # beta=100 overflows exp harmlessly (p1 -> 0)
        p1 = 1.0 / (1.0 + np.exp(beta * omega_n))
    bits = (np.random.random(len(omega_n)) < p1).astype(int)
    # string ordered q_{N-1} ... q_1 q_0
    return "".join(str(b) for b in bits[::-1])


def init_environment(circ, NS, omega_n, beta):
    bitstring = sample_boltzmann_zn(omega_n, beta)
    NE = len(bitstring)
    for n in range(NE):
        if bitstring[NE - 1 - n] == "1":   # bit n sits at position N-1-n
            circ.x(NS + n)


# ---------------------------------------------------------------- Part 2.7 SE_Coupling
def SE_Coupling(Lx, Ly):
    edge_set_dict = {(2, 2): list(range(12)),   # Environment qubit 12+n couples to System qubit n
                     }
    return edge_set_dict[(Lx, Ly)]


# ---------------------------------------------------------------- Part 2.7 evolve_HSE
def evolve_HSE(circ, NS, NE, dt, couplings, random_coupling, random_sign,
               SE_couplings, f_val, alpha):
    theta = 2 * alpha * f_val * (dt / 2)        # e^{-i alpha f P dt/2}  ->  theta = 2*c*t
    for n in range(NE):
        s = SE_couplings[n]
        e = n + NS
        op = couplings[random_coupling[n]]

        circ.h(e)                               # Environment X basis
        if op == "X":
            circ.h(s)
        elif op == "Y":
            circ.sdg(s)
            circ.h(s)

        if random_sign[n] == -1:
            circ.x(e)
            circ.rzz(theta, s, e)
            circ.x(e)
        else:
            circ.rzz(theta, s, e)

        if op == "X":
            circ.h(s)
        elif op == "Y":
            circ.h(s)
            circ.s(s)
        circ.h(e)


# ---------------------------------------------------------------- Part 2.7 evolve_HX
def evolve_HX(circ, NS, dt, gx):
    for i in range(NS):
        circ.rx(2 * gx * (dt / 2), i)


# ---------------------------------------------------------------- Part 2.7 evolve_HZ
# keep the provided import:  from utils.gibbs_circuit_gen_utilities import evolve_ZZ
def evolve_HZ(circ, NS, NE, Lx, Ly, dt, gz, omega_n):
    evolve_ZZ(circ, dt, Lx, Ly)
    for n in range(NE):
        circ.rz(2 * (-omega_n[n] / 2) * dt, NS + n)   # = -omega_n[n]*dt
    for i in range(NS):
        circ.rz(2 * gz * dt, i)


# ---------------------------------------------------------------- Part 2.7 one_Trot_step
def one_Trot_step(circ, NS, NE, Lx, Ly, dt, couplings, random_coupling, random_sign,
                  SE_couplings, f_val, alpha, gx, gz, omega_n):
    evolve_HSE(circ, NS, NE, dt, couplings, random_coupling, random_sign, SE_couplings, f_val, alpha)
    evolve_HX(circ, NS, dt, gx)
    evolve_HZ(circ, NS, NE, Lx, Ly, dt, gz, omega_n)
    evolve_HX(circ, NS, dt, gx)
    evolve_HSE(circ, NS, NE, dt, couplings, random_coupling, random_sign, SE_couplings, f_val, alpha)
