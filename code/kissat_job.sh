#!/bin/bash
#SBATCH --job-name=rado
#SBATCH --output=log_result_a.b.c.txt
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=8G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load kissat
cd /home/zamanl/scratch/kissat/build
./kissat /home/zamanl/scratch/clauses_a.b.c.cnf