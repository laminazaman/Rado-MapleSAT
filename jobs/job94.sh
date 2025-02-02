#!/bin/bash
#SBATCH --job-name=rado94
#SBATCH --output=output94.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 34300 14 14 25

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_34300_14.14.25.cnf > /home/zamanl/scratch/log_34300_14.14.25.txt