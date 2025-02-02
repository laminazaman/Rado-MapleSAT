#!/bin/bash
#SBATCH --job-name=rado77
#SBATCH --output=output77.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 4459 14 14 8

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_4459_14.14.8.cnf > /home/zamanl/scratch/log_4459_14.14.8.txt