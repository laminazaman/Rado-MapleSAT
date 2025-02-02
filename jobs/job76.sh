#!/bin/bash
#SBATCH --job-name=rado76
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 43940 13 13 20

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_43940_13.13.20.cnf > /home/zamanl/scratch/log_43940_13.13.20.txt