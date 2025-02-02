#!/bin/bash
#SBATCH --job-name=rado75
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 41743 13 13 19

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_41743_13.13.19.cnf > /home/zamanl/scratch/log_41743_13.13.19.txt