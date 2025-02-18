#!/usr/bin/env python3

# Script to summarize the results of Kissat logs and generate the R_3(ax+by=bz) table
# Pass -t to print a table of running times

import math
import subprocess
import glob
import re
import os
import sys

total_time_unsat = 0
total_time_sat = 0
count_missing = 0

print("%10s" % "b\\a", end="")
for a in range(1, 16):
	print("%10d" % a, end="")
print("")

for b in range(1, 26):
	print("%10d" % b, end="")
	for a in range(1, 16):
		if 2 <= a/b or 2 <= math.sqrt(b/a):
			print("%10s" % "inf", end="")
			continue
		g = math.gcd(a, b)
		pattern = f"logs/sb_log/log_*_{a//g}.{a//g}.{b//g}.txt"
		files = glob.glob(pattern)
		assert(len(files) <= 1)
		if len(files) == 1:
			n = int(re.search(f"logs/sb_log/log_(.*)_{a//g}\\.{a//g}\\.{b//g}.txt", files[0]).group(1))
			command = f"grep \"c process-time\" {pattern} | rev | cut -d' ' -f2 | rev"
			result = subprocess.run(command, shell=True, capture_output=True, text=True)
			if result.stdout[:-1] != "":
				total_time_unsat += float(result.stdout[:-1])
				if "-t" in sys.argv: print("%10s" % result.stdout[:-1], end="")
				else: print("%10d" % n, end="")
			else:
				print("%10s" % "?", end="")
			satfile = f"logs/sb_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt"
			if os.path.exists(satfile):
				command = f"grep \"c process-time\" {satfile} | rev | cut -d' ' -f2 | rev"
				result = subprocess.run(command, shell=True, capture_output=True, text=True)
				if result.stdout[:-1] != "":
					total_time_sat += float(result.stdout[:-1])
				else:
					count_missing += 1
			else:
				count_missing += 1
		else:
			print("%10s" % "?", end="")
	print("")

print("Total UNSAT time: %.2f sec" % total_time_unsat)
print("Total   SAT time: %.2f sec" % total_time_sat)
if count_missing > 1: print(f"{count_missing} SAT logs missing")
