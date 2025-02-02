#!/bin/bash
#SBATCH --job-name=rado41
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 32453 9 9 23

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_32453_9.9.23.cnf > /home/zamanl/scratch/log_32453_9.9.23.txt