#!/bin/bash
#SBATCH --job-name=rado71
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 32955 13 13 15

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_32955_13.13.15.cnf > /home/zamanl/scratch/log_32955_13.13.15.txt