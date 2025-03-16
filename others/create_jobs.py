f = open("others/results.txt", "r")
lines = f.readlines()
f.close()

results = []

for line in lines:
    a = int(line.strip().split(",")[0])
    b = int(line.strip().split(",")[1])
    c = int(line.strip().split(",")[2])
    result = int(line.strip().split(",")[3])
    results.append((a, b, c, result))

for i in range(0, 435):
    
    a, b, c, result = results[i]

    mem = 40
    if result < 10000:
        mem = 8
    elif result < 30000:
        mem = 16
    elif result < 70000:
        mem = 32

    content = f"""#!/bin/bash
#SBATCH --job-name=rado{i + 1}
#SBATCH --output=output/output{i + 1}.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=240:00:00
#SBATCH --mem={mem}G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10

chmod +x cedar_driver.sh
./cedar_driver.sh {result} {a} {b} {c} both"""
    
    f = open(f"jobs/job{i + 1}.sh", "w")
    f.write(content)
    f.close()