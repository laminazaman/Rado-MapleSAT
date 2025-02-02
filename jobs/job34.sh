#!/bin/bash
#SBATCH --job-name=rado34
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 11664 9 9 16

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_11664_9.9.16.cnf > /home/zamanl/scratch/log_11664_9.9.16.txt