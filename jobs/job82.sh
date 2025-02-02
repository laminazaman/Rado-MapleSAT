#!/bin/bash
#SBATCH --job-name=rado82
#SBATCH --output=output82.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 21952 14 14 13

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_21952_14.14.13.cnf > /home/zamanl/scratch/log_21952_14.14.13.txt