a = 30

f = open("help.txt", "w")

results = [31711, 4606, 1571, 3676, 439, 286, 28351, 3736, 1171, 94, 28591, 181, 28711, 3826, 43]

for b in range(2, 16):
    result = results[b - 1]
    f.write(f"python code/abc_clauses.py {result} {a} {b} {b}\n")
    f.write(f"kissat abb_log/cnf_files/clauses_{result}_{a}.{b}.{b}.cnf > abb_log/kissat_log/log_{result}_{a}.{b}.{b}.txt\n\n")

f.close()