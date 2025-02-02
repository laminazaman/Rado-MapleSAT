#!/bin/bash
#SBATCH --job-name=rado44
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 27951 11 11 6

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_27951_11.11.6.cnf > /home/zamanl/scratch/log_27951_11.11.6.txt