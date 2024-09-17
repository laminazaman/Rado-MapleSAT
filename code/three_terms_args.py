# multiple colours, three terms

from pysat.solvers import Solver
import math
import itertools
import sys
import time

k = 3 # number of colours
n = 1 # counter

# equation: ax + by = cz
global a, b, c, start

a = 2
b = 2
c = 2

coeffs = [a, b, -c]

# return mapped variable (integer from [1, r * n])
# col = colour of variable, pos = position of variable
def mapped_variable(col, pos):
    return (pos - 1) * k + col

# return colour of variable (integer from [1, r])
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

def symmetry_breaking_clauses():
    clauses = []
    clauses.append([mapped_variable(1, 1)])
    clauses.append([mapped_variable(2, 2)])
    return clauses

# extended Euclidean algorithm
def eea(a, b):
    r1, r2 = a, b
    x1, x2 = 1, 0
    y1, y2 = 0, 1

    while r2 != 0:
        q = r1 // r2
        r1, r2 = r2, r1 - q * r2
        x1, x2 = x2, x1 - q * x2
        y1, y2 = y2, y1 - q * y2

    return x1, y1, r1

# return list of x, y, z values that satisfy ax + by = c
def diophantine_solutions(a, b, c):
    x0, y0, gcd = eea(abs(a), abs(b))
    sols = []

    if c % gcd != 0:
        return sols

    x0 *= c // gcd
    y0 *= c // gcd

    if a < 0:
        x0 *= -1
    if b < 0:
        y0 *= -1

    if a > 0 and b > 0:
        start = max((1 - x0) * gcd / b, (y0 - n) * gcd / a)
        end = min((n - x0) * gcd / b, (y0 - 1) * gcd / a)
    elif a > 0 and b < 0:
        start = max((n - x0) * gcd / b, (y0 - n) * gcd / a)
        end = min((1 - x0) * gcd / b, (y0 - 1) * gcd / a)
    elif a < 0 and b > 0:
        start = max((1 - x0) * gcd / b, (y0 - 1) * gcd / a)
        end = min((n - x0) * gcd / b, (y0 - n) * gcd / a)
    elif a < 0 and b < 0:
        start = max((n - x0) * gcd / b, (y0 - 1) * gcd / a)
        end = min((1 - x0) * gcd / b, (y0 - n) * gcd / a)

    start = math.ceil(start)
    end = math.floor(end)

    for k in range(start, end + 1):
        x = x0 + k * (b // gcd)
        y = y0 - k * (a // gcd)
        sols.append((x, y))

    return sols

# return list of x, y, z values that satisfy ax + by = cz
def solve_equation(n):
    solutions = []
    
    x = n
    sols = diophantine_solutions(-b, c, a*n)
    for sol in sols:
        y = sol[0]
        z = sol[1]
        if a*x + b*y == c*z and 1 <= y and y <= n and 1 <= z and z <= n:
            solutions.append((x, y, z))

    if a != b:
        y = n
        sols = diophantine_solutions(-a, c, b*n)
        for sol in sols:
            x = sol[0]
            z = sol[1]
            if a*x + b*y == c*z and 1 <= x and x <= n and 1 <= z and z <= n:
                solutions.append((x, y, z))

    z = n
    sols = diophantine_solutions(a, b, c*n)
    for sol in sols:
        x = sol[0]
        y = sol[1]
        if a*x + b*y == c*z and 1 <= x and x <= n and 1 <= y and y <= n:
            solutions.append((x, y, z))

    return solutions

# validate coefficients by checking regularity
# Theorem 1.1 (i)
def regular(coeffs):
    for i in range(1, len(coeffs) + 1):
        for subset in itertools.combinations(coeffs, i):
            if sum(subset) == 0:
                return True
    return False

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

# converts model to RGB string
def toWord(model):
    model = [m % k for m in model if m > 0]
    cols = []
    
    current = model[0]
    count = 1

    for i in range (1, len(model)):
        if model[i] == current:
            count += 1
        else:
            cols.append(str(current) + "^" + str(count))
            current = model[i]
            count = 1

    cols.append(str(current) + "^" + str(count))
    return " + ".join(cols)

# consistency checking
def check(model, n):
    model = [m % k for m in model if m > 0]
    equation_solutions = solve_equation(n)

    for i in range(len(equation_solutions)):
        x = equation_solutions[i][0]
        y = equation_solutions[i][1]
        z = equation_solutions[i][2]

        if model[x - 1] == model[y - 1] and model[y - 1] == model[z - 1]:
            return "Monochromatic Solution Found"
    
    return ""

# validate coefficients by checking regularity
if regular(coeffs) == False:
    print("Not Regular")

# check that a theorem can be applied, output results
if theorems():
    print("R = %d" % (theorems()))
    exit(1)


if __name__ == "__main__":
    # parameters: a, b, c
    a = int(sys.argv[1])
    b = int(sys.argv[2])
    c = int(sys.argv[3])

    # Start value for n
    start = int(sys.argv[4])
    
    # Fixed colors for integers 3, 4, 5, ...
    ########################################
    n_fixed = int(sys.argv[5])
    fixed = []
    for i in range(n_fixed):
        fixed.append(int(sys.argv[6+i]))
    
    # Run:
    # python three_terms_args.py a b c start n_fixed col1, col2, col3, ...coln
    # Example
    # python three_terms_args.py 13 18 18 1 4 1 1 1 1
    # python three_terms_args.py 13 18 18 1 4 1 1 1 2
    # python three_terms_args.py 13 18 18 1 4 1 1 1 3
    # python three_terms_args.py 13 18 18 1 4 1 1 2 1
    # ...
    # python three_terms_args.py 13 18 18 1 4 3 3 3 3
    ########################################
    
    print(a, b, c, start, n_fixed, fixed)

    start_time = time.time()
    with Solver(use_timer = True) as s:
        # Generate symmetry breaking clauses        
        sb_clauses = symmetry_breaking_clauses()
        for sb_clause in sb_clauses:
            s.add_clause(sb_clause)        

        # Generate fixed color for variables constraints
        for i in range(n_fixed):
            s.add_clause([mapped_variable(fixed[i], 3+i)])    
        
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

            # Generate optional clauses
            for i in range(1, k + 1):
                s.add_clause(optional_clause(i, n))

            if n >= start:
                result = s.solve()

                # monochromatic solution found
                if result:
                    model = s.get_model()
                    # print("R > %d %s" % (n, check(model, n)))
                    print("R(%d %d %d) > %d" % (a, b, c, n))

                    # timeout
                    if n == 120000:
                        print("Result: %d\t%d\t%d\ttimeout" % (a, b, c))
                        break

                # no monochromatic solution found    
                else:
                    print("Result: %d\t%d\t%d\t%d" % (a, b, c, n))
                    break

            n += 1
    end_time = time.time()

    print(f"{a} {b} {c}")
    print(f"S {start}")
    print(f"F {n_fixed}")
    s = ""
    for i in range(n_fixed):
        print(fixed[i])
        s += str(fixed[i])+ "."
    if s == "":
        s = ".txt"
    else:
        s = f"_{s}txt"
    print(f"U {n}")
    print(f"T {end_time-start_time}")
    filename = f"log_{a}.{b}.{c}_{n_fixed}{s}"
    f = open(f"logs/{filename}", "w")
    f.write(f"{a} {b} {c}\n")
    f.write(f"S {start}\n")
    f.write(f"F {n_fixed}\n")
    for i in range(n_fixed):
        f.write(f"{fixed[i]}\n")
    f.write(f"U {n}\n")
    f.write(f"T {end_time-start_time}")
    f.close()