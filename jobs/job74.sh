#!/bin/bash
#SBATCH --job-name=rado74
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 39546 13 13 18

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_39546_13.13.18.cnf > /home/zamanl/scratch/log_39546_13.13.18.txt