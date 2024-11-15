#!/bin/bash
#SBATCH --job-name=rado
#SBATCH --output=output.txt
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=8G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load cadical
cd /home/zamanl/scratch/cadical/build
./cadical /home/zamanl/scratch/clauses.icnf