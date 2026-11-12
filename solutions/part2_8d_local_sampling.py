# QDC 2026 Track B: thermal-states, Part 2.8D (graded together with 2.8G, 1.5 pts).
# Replace the two TODO lines in the "Inspect and sample the Samplex locally" cell:
local_inputs = training_samplex.inputs().bind(parameter_values=local_values[0, 0, 0])   # init 0, twirl 0, basis 0 (Z)
sampled = training_samplex.sample(local_inputs, num_randomizations=2)                   # 2 random twirls, on the CPU
