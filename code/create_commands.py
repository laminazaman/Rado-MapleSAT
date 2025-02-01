a = 5

f = open("commands.txt", "w")

results = [2000, 875, 14, 750, 875, 1000, 1125, 1, 1958, 2400, 3445, 3675, 54, 5725, 8330, 12069, 16397]

for b in range(3, 20):
    result = results[b - 3]
    f.write(f"python code/abc_clauses.py {result} {a} {a} {b}\n")
    f.write(f"kissat aab_log/cnf_files/clauses_{result}_{a}.{a}.{b}.cnf > aab_log/kissat_log/log_{result}_{a}.{a}.{b}.txt\n\n")

f.close()