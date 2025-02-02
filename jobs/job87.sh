#!/bin/bash
#SBATCH --job-name=rado87
#SBATCH --output=output87.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=72:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat
python cedar_clauses.py 3087 14 14 18

cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_3087_14.14.18.cnf > /home/zamanl/scratch/log_3087_14.14.18.txt