#!/bin/bash
#SBATCH --job-name=rado51
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 17303 11 11 13

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_17303_11.11.13.cnf > /home/zamanl/scratch/log_17303_11.11.13.txt