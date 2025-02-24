results = [(15, 15, 8, 97875), (15, 15, 22, 74250), (15, 15, 23, 77625)]

for i in range(0, 2):
    
    a, b, c, result = results[i]

    mem = 42
    if result == 97875:
        mem = 44

    content = f"""#!/bin/bash
#SBATCH --job-name=rado{i + 1}
#SBATCH --output=output{i + 1}.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=240:00:00
#SBATCH --mem={mem}G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat

chmod +x cedar_driver.sh
./cedar_driver.sh {result} {a} {b} {c}"""
    
    f = open(f"job{i + 1}.sh", "w")
    f.write(content)
    f.close()