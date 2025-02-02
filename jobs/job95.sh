#!/bin/bash
#SBATCH --job-name=rado95
#SBATCH --output=output95.txt
#SBATCH --account=def-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 57375 15 15 14

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_57375_15.15.14.cnf > /home/zamanl/scratch/log_57375_15.15.14.txt