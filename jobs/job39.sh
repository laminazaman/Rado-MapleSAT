#!/bin/bash
#SBATCH --job-name=rado39
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 336 9 9 21

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_336_9.9.21.cnf > /home/zamanl/scratch/log_336_9.9.21.txt