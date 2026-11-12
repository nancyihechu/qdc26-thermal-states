# QDC 2026 Track B: thermal-states, Part 2.8 conceptual check (feedback only, 0 pts).
part2p8_answers = {
    "q1": "b",  # rzz(0.505) is non-Clifford; local_pauli is the only group that can twirl it (others: BuildError)
    "q2": "c",  # flips undo the random measurement twirl: logical bit = measured bit XOR flip
    "q3": "a",  # level 0 keeps the hand-built Trotter layers instead of re-synthesizing them
    "q4": "d",  # barriers fence each reset window so DD fills a bounded idle interval on the System
}
