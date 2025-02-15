#!/bin/bash
#SBATCH --job-name=rado21
#SBATCH --output=output21.txt
#SBATCH --account=rrg-cbright
#SBATCH --time=240:00:00
#SBATCH --mem=16G
#SBATCH --mail-user=zamanl@uwindsor.ca
#SBATCH --mail-type=ALL

module load python/3.10
pip install python-sat

chmod +x cedar_driver.sh
./cedar_driver.sh 13042 23 7 7