# QDC 2026 Track B: thermal-states, Part 2.9 helper (not graded).
# A Batch-mode variant of the notebook's submit_to_QPU (cell 96). The original stays unchanged.
#
# Same circuits, seeds, sweep and YAML format as submit_to_QPU, so retrieve_results() and the graders work
# unchanged. Three differences:
#   1. It builds ALL programs first, then submits them back to back inside one Batch. Building between
#      submissions (as the original does) leaves gaps in which the batch could go idle and time out.
#   2. Every job ID is written immediately: one row in evidence/job_log.csv and a rewrite of the YAML file
#      after each submission (the original writes the YAML only at the very end, so a crash loses all IDs).
#   3. It refuses to overwrite an existing JOB_FILE, so saved IDs are never lost and nothing is resubmitted
#      by accident (retrieve finished jobs instead).
import csv
import datetime
import gc

import yaml


def submit_to_QPU_batch(RUN_QPU, JOB_FILE, Lx, Ly, NS, BETAS, RESETS, BASE_SEED, N_RANDOMIZATIONS, N_SHOTS,
                        N_INIT, N_TWIRLS, NOISE_AMP=None, ALPHA=alpha, NTROT=nTrot, T_TOT=t_tot, GX=gx, GZ=gz,
                        LOG_FILE="../evidence/job_log.csv", PART="2.14"):
    if not isinstance(BETAS, (list, tuple)):
        BETAS = [BETAS]
    if not isinstance(RESETS, (list, tuple)):
        RESETS = [RESETS]
    if not RUN_QPU:
        print("RUN_QPU is False -> not submitting.")
        return None
    if backend is None:
        raise RuntimeError("Set CONNECT_TO_QPU=True and run the connect cell first.")
    if JOB_FILE.exists():
        raise FileExistsError(f"{JOB_FILE} already exists: retrieve those jobs instead of resubmitting.")

    from qiskit_ibm_runtime import Batch, Executor
    from qiskit_ibm_runtime.quantum_program import QuantumProgram

    noise = [0.0] if NOISE_AMP is None else list(NOISE_AMP)

    # ---- 1. build every program locally (no QPU) -----------------------------------------------------
    todo, job_ids = [], {}
    for beta in BETAS:
        for nreset in RESETS:
            base_seed = BASE_SEED + 100 * nreset + int(beta)          # same seeds as submit_to_QPU
            key = f"beta_{beta}_resets_{nreset}"
            job_ids[key] = {"beta": float(beta), "n_resets": int(nreset), "noise": noise,
                            "n_init": int(N_INIT), "n_twirls": int(N_TWIRLS),
                            "layout_key": [int(Lx), int(Ly)], "job_ids": {}}
            for randomization in range(N_RANDOMIZATIONS):
                instance_seed = base_seed + 30 * randomization
                templates, samplexes, _ = generate_gibbs_circuit(
                    backend, Lx, Ly, nreset, init_environment, H_tot_trot, hardware_layouts,
                    ALPHA=ALPHA, NTROT=NTROT, T_TOT=T_TOT, GX=GX, GZ=GZ,
                    beta=beta, noise=noise, seed=instance_seed, init_system=init_system)
                program = QuantumProgram(shots=N_SHOTS)
                for template, samplex in zip(templates, samplexes):
                    program.append_samplex_item(
                        template, samplex=samplex,
                        samplex_arguments={"parameter_values": samplex_parameter_values(
                            samplex, NS, N_INIT, N_TWIRLS, seed=instance_seed)},
                        shape=(N_INIT, N_TWIRLS, 2),          # (init, twirl, basis Z/X)
                    )
                todo.append((key, beta, nreset, randomization, instance_seed, program))
            print(f"built {key}: {N_RANDOMIZATIONS} programs")
    executions = sum(sum(int(np.prod(it.shape)) for it in p.items) * p.shots for *_, p in todo)
    print(f"\n{len(todo)} jobs, {executions:,} executions, "
          f"quick-formula estimate {len(todo) * 2 + 0.00035 * executions:.0f} s QPU")

    # ---- 2. submit back to back in one Batch, logging every ID as it goes out ------------------------
    with Batch(backend=backend) as batch:
        print("batch id:", batch.session_id)
        executor = Executor(mode=batch)
        for n, (key, beta, nreset, randomization, seed, program) in enumerate(todo):
            job = executor.run(program)
            jid = job.job_id()
            job_ids[key]["job_ids"][f"random_{randomization}"] = jid
            with open(LOG_FILE, "a", newline="") as f:
                csv.writer(f).writerow([datetime.datetime.now().isoformat(timespec="seconds"), PART, beta, nreset,
                                        backend.name, jid, "", sum(int(np.prod(it.shape)) for it in program.items) * program.shots,
                                        f"batch={batch.session_id}; random_{randomization}; seed={seed}; noise={noise}"])
            with JOB_FILE.open("w") as f:
                yaml.safe_dump(job_ids, f, sort_keys=False)
            print(f"  [{n + 1}/{len(todo)}] {key} random_{randomization}: {jid}")
        batch_id = batch.session_id
    # leaving the with-block closes the batch to NEW jobs; the submitted jobs still run.
    del todo
    gc.collect()
    print("\nSaved job IDs to", JOB_FILE, "and", LOG_FILE)
    return batch_id
