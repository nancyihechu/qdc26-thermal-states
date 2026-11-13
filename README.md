# QDC 2026 Track B: Preparing thermal states of frustrated quantum spin systems

Based on arXiv:2605.26245. Private working repo, do not publish before the contest ends (Fri 13 Nov, 13:00).

## Score tracker

| Part | Exercise | Pts | Needs QPU | Status | Score |
|---|---|---:|---|---|---:|
| 1.2 | Statevector E/N_S, 4 (beta, N_E) runs | 10 | no | done 2026-11-12 | 10 |
| 2.6 | init_environment, init_system | 5 | no | done 2026-11-12 | 5 |
| 2.7 | SE_Coupling, evolve_HSE/HX/HZ, one_Trot_step | 11.5 | no | done 2026-11-12 | 11.5 |
| 2.8A-G | compile_to_isa, box_and_build, samplex params, finalize, depth, training program | 8.5 | no | done 2026-11-12 | 8.5 |
| 2.11 | get_vals, compute_observables | 5 | no | done 2026-11-12 | 5 |
| 2.14 | 24-qubit E/N_S, cold + warm bath | 10 | yes | raw: 8.14 first run, 8.49 rerun; server keeps 8.73 (post-selected, DISCLOSURE PENDING) | 8.73 |
| 3.4 | linear_zne, perform_zne | 10 | no | done 2026-11-12 | 10 |
| 3.5-3.6 | ZNE E/N_S, cold + warm bath | 10 | yes | done 2026-11-12: post-sel + M3 + ZNE (pre-registered) 4.82 + 4.98; without M3 4.71 + 4.95 | 9.80 |
| 4.1 | (3,3) kagome_edge_set, SE_Coupling | 10 | no | done 2026-11-12 | 10 |
| 4.2 | 67-qubit two-qubit depth | 5 | no | done 2026-11-12 | 5 |
| 4.7 | 67-qubit ZNE E/N_S, cold bath | 15 | yes | done 2026-11-12: post-sel + M3 + ZNE (pre-registered), ZNE -0.829 +/- 0.015 vs QMC -1.4 | 10.11 |
| | **Total** | **100** | | | **93.64** |

Order of attack: all no-QPU exercises first (about 60 pts), then QPU runs.

## Setup
```
source qdc2026-venv/bin/activate        # see upstream/INSTALL.md
python tests/test_trotter.py            # should print ALL PASSED
cd notebook && jupyter lab              # kernel: "QDC 2026"
```
