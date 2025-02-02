#!/bin/bash
#SBATCH --job-name=rado58
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 26620 11 11 20

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_26620_11.11.20.cnf > /home/zamanl/scratch/log_26620_11.11.20.txt