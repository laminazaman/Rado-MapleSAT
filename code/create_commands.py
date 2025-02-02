a = 15

f = open("commands.txt", "w")

results = [(9, 2000), (10, 243), (12, 875), (15, 14), (18, 750), (20, 108), (21, 875), (24, 1000), (25, 135)]

for (b, result) in results:
    f.write(f"python code/abc_clauses.py {result} {a} {a} {b}\n")
    f.write(f"kissat aab_log/cnf_files/clauses_{result}_{a}.{a}.{b}.cnf > aab_log/kissat_log/log_{result}_{a}.{a}.{b}.txt\n\n")

f.close()