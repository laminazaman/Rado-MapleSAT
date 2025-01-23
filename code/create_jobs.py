import os

folder = "log/kissat_log"
coeffs = []
results = []

# process filenames
for fname in os.listdir(folder):
    result = int(fname.split("_")[1])
    a = int(fname.split("_")[2].split(".")[0])
    b = int(fname.split("_")[2].split(".")[1])
    c = int(fname.split("_")[2].split(".")[2])
    results.append(result - 1)
    coeffs.append((a, b, c))

# generate files
for i in range(len(results)):
    fname = "job" + str(i + 1) + ".sh"
    file = open(fname, "w")

    result = results[i]
    a = coeffs[i][0]
    b = coeffs[i][1]
    c = coeffs[i][2]

    content = f"""#!/bin/bash
#SBATCH --job-name=rado{i + 1}
#SBATCH --output=output{i + 1}.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python generate_clauses.py {result} {a} {c}"""
    
    file.write(content)
    file.close()