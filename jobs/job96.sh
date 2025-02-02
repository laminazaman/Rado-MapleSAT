#!/bin/bash
#SBATCH --job-name=rado96
#SBATCH --output=output96.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=32G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 54000 15 15 16

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_54000_15.15.16.cnf > /home/zamanl/scratch/log_54000_15.15.16.txt