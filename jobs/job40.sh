#!/bin/bash
#SBATCH --job-name=rado40
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 25047 9 9 22

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_25047_9.9.22.cnf > /home/zamanl/scratch/log_25047_9.9.22.txt