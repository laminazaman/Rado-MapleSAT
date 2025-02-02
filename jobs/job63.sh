#!/bin/bash
#SBATCH --job-name=rado63
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 47850 11 11 25

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_47850_11.11.25.cnf > /home/zamanl/scratch/log_47850_11.11.25.txt