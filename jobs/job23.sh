#!/bin/bash
#SBATCH --job-name=rado23
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 12393 9 9 5

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_12393_9.9.5.cnf > /home/zamanl/scratch/log_12393_9.9.5.txt