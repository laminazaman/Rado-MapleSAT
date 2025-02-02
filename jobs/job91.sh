#!/bin/bash
#SBATCH --job-name=rado91
#SBATCH --output=output91.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 3773 14 14 22

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_3773_14.14.22.cnf > /home/zamanl/scratch/log_3773_14.14.22.txt