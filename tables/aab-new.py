#!/usr/bin/env python3

# Script to summarize the results of Kissat logs and generate the R_3(ax+by=bz) table
# Pass -t to print a table of running times, -m for memory usage, and -c for the number of clauses

import math
import subprocess
import glob
import re
import os
import sys

total_time_unsat = 0
total_time_sat = 0
max_mem = 0
warnings = ""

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
		pattern = f"logs/new_log/log_*_{a//g}.{a//g}.{b//g}.txt"
		files = glob.glob(pattern)

		assert(len(files) <= 1)

		command = f"grep \"cedar.computecanada.ca\" -q logs/new_log/log_*_{a//g}.{a//g}.{b//g}.txt 2> /dev/null"
		result = subprocess.run(command, shell=True)

		if len(files) > 0 and result.returncode != 0:
			warnings += f"Warning: Log logs/new_log/log_*_{a//g}.{a//g}.{b//g}.txt was not run on Cedar\n"

		if len(files) == 1:
			n = int(re.search(f"logs/new_log/log_(.*)_{a//g}\\.{a//g}\\.{b//g}.txt", files[0]).group(1))

			if "-t" in sys.argv: command = f"grep \"c process-time\" {pattern} | rev | cut -d' ' -f2 | rev"
			elif "-m" in sys.argv: command = f"grep \"c maximum-resident-set-size\" {pattern} | rev | cut -d' ' -f2 | rev"
			elif "-c" in sys.argv: command = f"grep \"p cnf\" {pattern} | rev | cut -d' ' -f2 | rev"
			else: command = f"grep \"c process-time\" {pattern} | rev | cut -d' ' -f2 | rev"

			result = subprocess.run(command, shell=True, capture_output=True, text=True)

			if result.stdout[:-1] != "":
				command = f"grep \"s UNSAT\" -q logs/new_log/log_{n}_{a//g}.{a//g}.{b//g}.txt"

				if subprocess.run(command, shell=True).returncode != 0:
					warnings += f"Warning: Log logs/new_log/log_{n}_{a//g}.{a//g}.{b//g}.txt was not shown UNSAT\n"

				total_time_unsat += float(result.stdout[:-1].rstrip("'"))

				if "-t" in sys.argv: print("%10s" % result.stdout[:-1], end="")
				elif "-m" in sys.argv: 
					if int(result.stdout[:-1]) > max_mem:
						max_mem = int(result.stdout[:-1])
					print("%10s" % result.stdout[:-1], end="")
				elif "-c" in sys.argv: print("%10s" % result.stdout[:-1].rstrip("'"), end="")
				else: print("%10d" % n, end="")

			else:
				print("%10s" % "?", end="")
				continue

			satfile = f"logs/new_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt"

			if os.path.exists(satfile):
				command = f"grep \"s SAT\" -q logs/new_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt"

				if subprocess.run(command, shell=True).returncode != 0:
					warnings += f"Warning: Log logs/new_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt was not shown SAT\n"
					continue

				command = f"grep \"c process-time\" {satfile} | rev | cut -d' ' -f2 | rev"
				result = subprocess.run(command, shell=True, capture_output=True, text=True)

				if result.stdout[:-1] != "":
					total_time_sat += float(result.stdout[:-1])

				else:
					warnings += f"Warning: Log logs/new_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt did not record a process time\n"

			else:
				warnings += f"Warning: Log logs/new_sat/sat_{n-1}_{a//g}.{a//g}.{b//g}.txt is missing\n"

		else:
			print("%10s" % "?", end="")

	print("")

if "-m" not in sys.argv and "-c" not in sys.argv:
	print("Total UNSAT time: %.2f sec" % total_time_unsat)
	print("Total   SAT time: %.2f sec" % total_time_sat)
	print("Total time: %.2f hours" % ((total_time_sat+total_time_unsat)/3600))
elif "-m" in sys.argv:
	print("Maximum Memory Usage: %d MB" % max_mem)

print(warnings, end="")
