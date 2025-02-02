#!/bin/bash
#SBATCH --job-name=rado92
#SBATCH --output=output92.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 31556 14 14 23

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_31556_14.14.23.cnf > /home/zamanl/scratch/log_31556_14.14.23.txt