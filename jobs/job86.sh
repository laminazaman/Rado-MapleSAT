#!/bin/bash
#SBATCH --job-name=rado86
#SBATCH --output=output86.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 23324 14 14 17

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_23324_14.14.17.cnf > /home/zamanl/scratch/log_23324_14.14.17.txt