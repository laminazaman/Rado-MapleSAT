#!/bin/bash
#SBATCH --job-name=rado44
#SBATCH --output=output44.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=240:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat

chmod +x cedar_driver.sh
./cedar_driver.sh 28351 30 7 7