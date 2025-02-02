#!/bin/bash
#SBATCH --job-name=rado55
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 22627 11 11 17

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_22627_11.11.17.cnf > /home/zamanl/scratch/log_22627_11.11.17.txt