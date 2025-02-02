#!/bin/bash
#SBATCH --job-name=rado_243_6.6.4
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=8G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 243 6 6 4

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_243_6.6.4.cnf > /home/zamanl/scratch/log_243_6.6.4.txt