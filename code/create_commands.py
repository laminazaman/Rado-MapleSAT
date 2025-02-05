results = open("others/abb_results.txt", "r")
f = open("commands.txt", "w")

count = 1

for line in results:
    values = line.split(",")
    a, b, c, result = int(values[0]), int(values[1]), int(values[2]), int(values[3])

    if count >= 51 and count <= 100:
        f.write(f"python code/generate_clauses.py {result} {a} {b} {c}\n")
        f.write(f"kissat clauses_{result}_{a}.{b}.{c}.cnf > abb_log/sb_log/log_{result}_{a}.{b}.{c}.txt\n\n")

    count += 1

results.close()
f.close()