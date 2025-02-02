#!/bin/bash
#SBATCH --job-name=rado42
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 432 9 9 24

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_432_9.9.24.cnf > /home/zamanl/scratch/log_432_9.9.24.txt