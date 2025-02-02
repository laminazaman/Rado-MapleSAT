#!/bin/bash
#SBATCH --job-name=rado28
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 7290 9 9 10

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_7290_9.9.10.cnf > /home/zamanl/scratch/log_7290_9.9.10.txt