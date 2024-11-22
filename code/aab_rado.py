# multiple colours, three terms

from pysat.solvers import Solver, Cadical153
import math
import sys
import time

k = 3 # number of colours
n = 1 # counter
start = 1 # starting point

# equation: ax + by = cz
a = int(sys.argv[1])
b = a
c = int(sys.argv[2])

# fix colours for 2, 3, 4, ...
fixed = []
n_fixed = len(fixed)
s = ".".join(map(str, fixed))

# filenames
if n_fixed == 0:
    log_name = f"log_{a}.{b}.{c}_{n_fixed}.txt"
    sat_name = f"sat_{a}.{b}.{c}_{n_fixed}.txt"
else:
    log_name = f"log_{a}.{b}.{c}_{n_fixed}_{s}.txt"
    sat_name = f"sat_{a}.{b}.{c}_{n_fixed}_{s}.txt"

start_time = time.time()
number_colouring = "None"
exponent_colouring = "None"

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

# avoid different permutations of the same colouring
def symmetry_breaking_clauses():
    clauses = []
    clauses.append([mapped_variable(1, 1)])
    clauses.append([mapped_variable(1, 2), mapped_variable(2, 2)])
    return clauses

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
    
# converts model to numbers (0, 1, 2)
def toNumbers(model):
    cols = ""
    for m in model:
        if m > 0:
            cols += str(m % k)
    return cols

# converts model to exponents (form: k^{n})
def toExponents(model):
    model = [m % k for m in model if m > 0]
    cols = []
    
    current = model[0]
    count = 1

    for i in range (1, len(model)):
        if model[i] == current:
            count += 1
        else:
            cols.append(str(current) + "^{" + str(count) + "}")
            current = model[i]
            count = 1

    cols.append(str(current) + "^{" + str(count) + "}")
    return " ".join(cols)

# implement exact formulas for families of 3-colour Rado numbers
# Theorem 1.2 from ISAAC paper
def theorems():
    if a == 1 and b == -1 and c >= 1: # eqn: x - y = (m - 2)z
        m = c + 2
        return m**3 - m**2 - m - 1
    elif a == -b and c == a - 1 and a >= 3: # eqn: a(x - y) = (a - 1)z
        return a**3 + (a - 1)**2
    elif a == -b and c >= 1 and a >= c + 2 and math.gcd(a, c) == 1: # eqn: a(x - y) = bz
        return a**3
    else:
        return 0

# check that a theorem can be applied, output results
if theorems():
    f = open(log_name, "w")
    f.write("%d\t%d\t%d\t%d\n" % (a, b, c, theorems()))
    f.close()
    exit(1)

with Cadical153(use_timer = True) as s:
    
    # generate symmetry breaking clauses
    sb_clauses = symmetry_breaking_clauses()
    for sb_clause in sb_clauses:
        s.add_clause(sb_clause)

    # generate fixed colours for variable constraints
    for i in range(n_fixed):
        s.add_clause([mapped_variable(fixed[i], i + 2)])

    while True:

        # generate positive clauses
        s.add_clause(positive_clause(n))

        # list of x, y, z values that satisfy ax + by = cz
        equation_solutions = solve_equation(n)

        # generate negative clauses
        for i in range(len(equation_solutions)):
            x = equation_solutions[i][0]
            y = equation_solutions[i][1]
            z = equation_solutions[i][2]

            for j in range(1, k + 1):
                s.add_clause(negative_clause(j, x, y, z))

        # generate optional clauses
        for i in range(1, k + 1):
            s.add_clause(optional_clause(i, n))

        # track results
        if n >= start:
            result = s.solve()
            end_time = time.time()

            if result:
                f = open(log_name, "w")
                f.write("S %d\n" % (n))
                f.close()

                number_colouring = toNumbers(s.get_model())
                exponent_colouring = toExponents(s.get_model())

                # timeout
                if n == 120000:
                    break

            else:
                print("%d %d %d %d" % (a, b, c, n))
                break

        n += 1

# log (n - 1) results
f = open(sat_name, "w")
f.write("S %d\n" % (n - 1))
f.write("Number Colouring: %s\n" % (number_colouring))
f.write("Exponent Colouring: %s\n" % (exponent_colouring))
f.close()

# log (n) results
f = open(log_name, "w")
f.write("%d %d %d\n" % (a, b, c))
f.write("S %d\n" % (start))
f.write("F %d\n" % (n_fixed))

for i in range(n_fixed):
    f.write("%d\n" % (fixed[i]))

f.write("U %d\n" % (n))
f.write("T %.2f\n" % (end_time - start_time))
f.close()