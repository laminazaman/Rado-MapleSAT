#!/bin/bash
#SBATCH --job-name=rado78
#SBATCH --output=output78.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 30184 14 14 9

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_30184_14.14.9.cnf > /home/zamanl/scratch/log_30184_14.14.9.txt