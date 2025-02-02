#!/bin/bash
#SBATCH --job-name=rado88
#SBATCH --output=output88.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 26068 14 14 19

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_26068_14.14.19.cnf > /home/zamanl/scratch/log_26068_14.14.19.txt