#!/bin/bash
#SBATCH --job-name=rado50
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 15972 11 11 12

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_15972_11.11.12.cnf > /home/zamanl/scratch/log_15972_11.11.12.txt