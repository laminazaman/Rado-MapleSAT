infile = open("temp.txt", "r")
outfile = open("clauses.cnf", "w")

lines = infile.readlines()

outfile.write("p cnf 3 %d\n" % (len(lines)))
outfile.writelines(lines)

infile.close()
outfile.close()