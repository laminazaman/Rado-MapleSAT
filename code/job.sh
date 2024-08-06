#!/bin/bash
#SBATCH --job-name=rado
#SBATCH --output=output_%j.txt
#SBATCH --account=def-cbright
#SBATCH --time=24:00:00
#SBATCH --mem=4G

module load python/3.10
pip install python-sat
python rado.py