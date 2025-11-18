#!/bin/bash
#SBATCH --job-name=triangle
#SBATCH --output=triangle.txt
#SBATCH --account=def-cbright
#SBATCH --time=48:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
module load scipy-stack
source z3pysat/bin/activate

cd triangle
python polynomials.py
python solve.py