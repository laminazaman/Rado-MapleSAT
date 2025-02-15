#!/bin/bash
#SBATCH --job-name=rado8
#SBATCH --output=output8.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=240:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat

chmod +x cedar_driver.sh
./cedar_driver.sh 12996 23 6 6