#!/bin/bash
#SBATCH --job-name=rado1
#SBATCH --output=output1.txt
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=8G

module load python/3.10
pip install python-sat
python rado1.py