# ax + ay = bz, multiple colours

from pysat.solvers import Solver, Cadical153
import math
import sys

k = 3 # number of colours
n = 1 # counter
result = int(sys.argv[1]) # expected result
clause_count = 0

# equation: ax + ay = cz
a = int(sys.argv[2])
b = a
c = int(sys.argv[3])

# return mapped variable (integer from [1, k * n])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (pos - 1) * k + col

# return colour of variable (integer from [1, k])
# var = mapped variable
def variable_colour(var):
    if var % k == 0:
        return k
    else:
        return var % k

# return position of variable (integer from [1, n])
# var = mapped variable
def variable_position(var):
    return math.ceil(var / k)

# one position can be any of the given colours
def positive_clause(pos):
    clause = []
    for i in range(1, k + 1):
        clause.append(mapped_variable(i, pos))
    return clause

# three specified positions don't form a monochromatic solution
def negative_clause(col, x, y, z):
    clause = []
    clause.append(mapped_variable(col, x))
    clause.append(mapped_variable(col, y))
    clause.append(mapped_variable(col, z))
    clause = [-i for i in clause]
    return clause

# one position can't be a specified colour
def optional_clause(col, pos):
    clause = []
    for i in range(1, k + 1):
        if i != col:
            clause.append(mapped_variable(i, pos))
    clause = [-i for i in clause]
    return clause

# return list of x, y, z values that satisfy ax + by = cz
def solve_equation(n):
    solutions = []

    end = (n * c) // (2 * a)
    
    x = n
    for y in range(1, end + 1):
        z = (a * x + b * y) // c
        if a*x + b*y == c*z and 1 <= y and y <= n and 1 <= z and z <= n:
            solutions.append((x, y, z))

    z = n
    for x in range(1, end + 1):
        y = (c * z - a * x) // b
        if a*x + b*y == c*z and 1 <= x and x <= n and 1 <= y and y <= n:
            solutions.append((x, y, z))

    return solutions

def write_clause(clause, file):
    file.write(" ".join(map(str, clause)) + " 0\n")

cnf_file = open("clauses.cnf", "w")

with Cadical153(use_timer = True) as s:

    cnf_file.write("p cnf 3 93954495\n")

    while True:

        # generate symmetry breaking clauses
        if n == 1:
            write_clause([mapped_variable(1, n)], cnf_file)
            clause_count += 1
        elif n == 2:
            write_clause([mapped_variable(1, n), mapped_variable(2, n)], cnf_file)
            clause_count += 1

        # generate positive clauses
        write_clause(positive_clause(n), cnf_file)
        clause_count += 1

        # list of x, y, z values that satisfy ax + by = cz
        equation_solutions = solve_equation(n)

        # generate negative clauses
        for i in range(len(equation_solutions)):
            x = equation_solutions[i][0]
            y = equation_solutions[i][1]
            z = equation_solutions[i][2]

            for j in range(1, k + 1):
                write_clause(negative_clause(j, x, y, z), cnf_file)
                clause_count += 1

        # generate optional clauses
        for i in range(1, k + 1):
            write_clause(optional_clause(i, n), cnf_file)
            clause_count += 1

        # print results
        if n == result:
            print("%d %d %d %d %d" % (a, b, c, n, clause_count))
            break
        else:
            print("%d\n" % (n))

        n += 1

cnf_file.close()