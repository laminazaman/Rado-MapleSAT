#!/bin/bash
#SBATCH --job-name=rado93
#SBATCH --output=output93.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 4116 14 14 24

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_4116_14.14.24.cnf > /home/zamanl/scratch/log_4116_14.14.24.txt