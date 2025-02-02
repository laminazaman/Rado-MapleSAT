a = 15

results = [(14, 57375), (16, 54000)]

start = 1
end = 2

last = 94

i = 0

for (b, result) in results:
    i += 1

    mem = 16
    if result > 30000:
        mem = 32

    content = f"""#!/bin/bash
#SBATCH --job-name=rado{last + i}
#SBATCH --output=output{last + i}.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem={mem}G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py {result} {a} {a} {b}

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_{result}_{a}.{a}.{b}.cnf > /home/zamanl/scratch/log_{result}_{a}.{a}.{b}.txt"""
    
    f = open(f"jobs/job{last + i}.sh", "w")
    f.write(content)
    f.close()