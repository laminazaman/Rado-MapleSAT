#!/bin/bash
#SBATCH --job-name=rado31
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 9477 9 9 13

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_9477_9.9.13.cnf > /home/zamanl/scratch/log_9477_9.9.13.txt