# QDC 2026 Track B: thermal-states, Part 2.8G (graded together with 2.8D, 1.5 pts).
# Replace the TODO arguments in the training QuantumProgram cell (no job is submitted here):
training_program.append_samplex_item(
    training_template,                                        # the parameterized, boxed-and-built circuit
    samplex=training_samplex,                                 # its matching Samplex (fills twirls + flips)
    samplex_arguments={"parameter_values": training_values},  # sweep from 2.8C, shape (1, 2, 2, n_params)
    shape=(training_values.shape[0], training_values.shape[1], training_values.shape[2]),  # (inits, twirls, bases) = (1, 2, 2)
)
