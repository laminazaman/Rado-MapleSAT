#!/bin/bash
#SBATCH --job-name=rado52
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 18634 11 11 14

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_18634_11.11.14.cnf > /home/zamanl/scratch/log_18634_11.11.14.txt