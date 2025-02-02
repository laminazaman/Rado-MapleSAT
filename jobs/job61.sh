#!/bin/bash
#SBATCH --job-name=rado61
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 35926 11 11 23

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_35926_11.11.23.cnf > /home/zamanl/scratch/log_35926_11.11.23.txt