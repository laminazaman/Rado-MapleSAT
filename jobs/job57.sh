#!/bin/bash
#SBATCH --job-name=rado57
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 25289 11 11 19

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_25289_11.11.19.cnf > /home/zamanl/scratch/log_25289_11.11.19.txt