#!/bin/bash
#SBATCH --job-name=rado2
#SBATCH --output=output2.txt
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=8G

module load python/3.10
pip install python-sat
python rado2.py