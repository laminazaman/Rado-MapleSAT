#!/bin/bash
#SBATCH --job-name=rado90
#SBATCH --output=output90.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 54 14 14 21

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_54_14.14.21.cnf > /home/zamanl/scratch/log_54_14.14.21.txt