#!/bin/bash
#SBATCH --job-name=rado53
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 19965 11 11 15

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_19965_11.11.15.cnf > /home/zamanl/scratch/log_19965_11.11.15.txt