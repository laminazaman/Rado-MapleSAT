f = open("logs/tables/table1.txt", "r")
lines = f.readlines()
f.close()

modes = ["generate", "maplesat", "phase-init", "phase-reward"]

f = open("logs/tables/commands.txt", "w")

for line in lines:
    line = line.strip()
    R = int(line.split(',')[0])
    a = int(line.split(',')[1])
    b = int(line.split(',')[2])
    c = int(line.split(',')[3])
    cov = b * b * max(a + 1, b) / R 
    if R <= 10000 and b > 1 and cov >= 0.5:
        if a <= 20 and b <= 7: continue
        for mode in modes:
            command = f"./driver.sh {R} {a} {b} {c} {mode} {b}\n"
            f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R}_{a}.{b}.{c}.cnf\n"
        f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R - 1}_{a}.{b}.{c}.cnf\n"
        f.write(command)

f.close()

f = open("logs/tables/table2.txt", "r")
lines = f.readlines()
f.close()

f = open("logs/tables/commands.txt", "a")

for line in lines:
    line = line.strip()
    R = int(line.split(',')[0])
    a = int(line.split(',')[1])
    b = int(line.split(',')[2])
    c = int(line.split(',')[3])
    if a == 8 and R <= 10000:
        for mode in modes:
            command = f"./driver.sh {R} {a} {b} {c} {mode} {a}\n"
            f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R}_{a}.{b}.{c}.cnf\n"
        f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R - 1}_{a}.{b}.{c}.cnf\n"
        f.write(command)

f.close()