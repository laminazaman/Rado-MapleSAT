f = open("logs/tables/table1.txt", "r")
lines = f.readlines()
f.close()

modes = ["generate", "phase-reward"]

f = open("logs/tables/commands.txt", "w")

# b <= 8
for line in lines:
    line = line.strip()
    R = int(line.split(',')[0])
    a = int(line.split(',')[1])
    b = int(line.split(',')[2])
    c = int(line.split(',')[3])
    if a <= 20 and b <= 7:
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

# a <= 8
for line in lines:
    line = line.strip()
    R = int(line.split(',')[0])
    a = int(line.split(',')[1])
    b = int(line.split(',')[2])
    c = int(line.split(',')[3])
    if a <= 7 and b <= 20:
        for mode in modes:
            command = f"./driver.sh {R} {a} {b} {c} {mode} {a}\n"
            f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R}_{a}.{b}.{c}.cnf\n"
        f.write(command)
        command = f"rm logs/clauses/cnf_files/clauses_{R - 1}_{a}.{b}.{c}.cnf\n"
        f.write(command)

f.close()