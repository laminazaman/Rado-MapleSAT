#!/usr/bin/env python3

# Script to summarize the results of older Kissat logs and generate the R_3(ax+by=bz) table
# Pass -t to print a table of running times
# Warning: This script does not check lower bounds as those logs are not available

import math
import subprocess
import glob
import re
import os
import sys

total_time_unsat = 0

print("%10s" % "a\\b", end="")
for b in range(1, 16):
	print("%10d" % b, end="")
print("")

for a in range(1, 31):
	print("%10d" % a, end="")
	for b in range(1, 16):
		g = math.gcd(a, b)
		pattern = f"logs/kissat_log/log_*_{a//g}.{b//g}.{b//g}.txt"
		files = glob.glob(pattern)
		assert(len(files) <= 1)
		command = f"grep \"cedar.computecanada.ca\" -q logs/kissat_log/log_*_{a//g}.{b//g}.{b//g}.txt 2> /dev/null"
		result = subprocess.run(command, shell=True)
		if len(files) == 1 and result.returncode == 0:
			n = int(re.search(f"logs/kissat_log/log_(.*)_{a//g}\\.{b//g}\\.{b//g}.txt", files[0]).group(1))
			command = f"grep \"c process-time\" {pattern} | rev | cut -d' ' -f2 | rev"
			result = subprocess.run(command, shell=True, capture_output=True, text=True)
			if result.stdout[:-1] != "":
				total_time_unsat += float(result.stdout[:-1])
				if "-t" in sys.argv: print("%10s" % result.stdout[:-1], end="")
				else: print("%10d" % n, end="")
			else:
				print("%10s" % "?", end="")
		else:
			print("%10s" % "?", end="")
	print("")

print("Total UNSAT time: %.2f sec" % total_time_unsat)
