#!/bin/bash
#SBATCH --job-name=rado49
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 14 11 11 11

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_14_11.11.11.cnf > /home/zamanl/scratch/log_14_11.11.11.txt