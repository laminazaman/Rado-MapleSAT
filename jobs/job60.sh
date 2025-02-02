#!/bin/bash
#SBATCH --job-name=rado60
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 1 11 11 22

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_1_11.11.22.cnf > /home/zamanl/scratch/log_1_11.11.22.txt