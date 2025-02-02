#!/bin/bash
#SBATCH --job-name=rado29
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 8019 9 9 11

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_8019_9.9.11.cnf > /home/zamanl/scratch/log_8019_9.9.11.txt